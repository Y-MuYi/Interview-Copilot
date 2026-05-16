"""Interview Copilot - 入口。默认启动 Web 服务，--cli 进入 CLI 模式。"""

import argparse
import sys
from pathlib import Path

from src.interview.engine import run_interview, score_answer, generate_report
from src.io.importer import import_questions, merge_questions, rebuild_index
from src.io.exporter import export_resume_report, export_scenario_questions, export_jd_match_report
from src.resume.analyzer import extract_text_from_pdf, analyze_resume, extract_skills, analyze_jd_match
from src.user.manager import (
    get_or_create_user_id, save_skills, load_skills,
    save_resume, list_resumes, load_resume, get_resume_meta,
    save_analyze_report,
)
from src.rag.knowledge_base import retrieve
from src.core.llm_client import get_llm
from src.core.history import ConversationHistory
from src.delivery.manager import (
    add_record, list_records, update_record, delete_record,
    get_record, get_stats, import_from_json,
)
from src.db.models import DELIVERY_STATUSES


def _run_web():
    import uvicorn
    from api.app import app
    uvicorn.run(app, host="0.0.0.0", port=8000)
    """交互式解析简历 PDF，返回 (pdf_path, resume_text) 或 None。"""
    path = input("请输入简历 PDF 文件路径：").strip()
    if not path:
        print("路径为空，已取消。")
        return None

    pdf_path = Path(path)
    if not pdf_path.exists():
        print(f"文件不存在: {pdf_path}")
        return None
    if pdf_path.suffix.lower() != ".pdf":
        print("仅支持 PDF 文件。")
        return None

    print("\n正在提取简历文本...")
    try:
        resume_text = extract_text_from_pdf(pdf_path)
    except Exception as e:
        print(f"PDF 解析失败: {e}")
        return None

    if not resume_text.strip():
        print("未提取到任何文本内容，请检查 PDF 文件。")
        return None

    print(f"已提取 {len(resume_text)} 字符。")
    return pdf_path, resume_text


def _get_or_upload_resume(user_id: str) -> tuple[str, str, str] | None:
    """获取用户简历：列出已有简历供选择，没有则提示上传。返回 (resume_id, resume_text, pdf_name) 或 None。"""
    resumes = list_resumes(user_id)
    if resumes:
        print(f"\n用户 {user_id} 已有 {len(resumes)} 份简历：")
        for i, r in enumerate(resumes, 1):
            print(f"  {i}. {r['pdf_name'] or r['resume_id']} ({r['text_length']} 字符)")
        print(f"  {len(resumes) + 1}. 上传新简历")
        print(f"  0. 取消")
        choice = input("请选择：").strip()
        if choice == "0" or not choice:
            return None
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(resumes):
                r = resumes[idx - 1]
                text = load_resume(user_id, r["resume_id"])
                return r["resume_id"], text, r["pdf_name"]

    print(f"请上传简历。")
    result = _parse_resume_pdf()
    if not result:
        return None
    pdf_path, resume_text = result
    resume_id = save_resume(user_id, resume_text, pdf_path.name)
    print(f"简历已保存。")
    return resume_id, resume_text, pdf_path.name


def _upload_resume():
    """上传简历：解析 PDF 并持久化到用户目录。"""
    user_id = get_or_create_user_id()
    if not user_id:
        print("已取消。")
        return

    result = _parse_resume_pdf()
    if not result:
        return
    pdf_path, resume_text = result
    resume_id = save_resume(user_id, resume_text, pdf_path.name)
    print(f"简历已保存（ID: {resume_id}）")


def _resume_management():
    """简历管理子菜单。"""
    while True:
        print("\n--- 简历管理 ---")
        print("1. 上传简历")
        print("2. 简历点评")
        print("3. 岗位匹配分析")
        print("4. 返回主菜单")

        sub = input("\n请选择 [1-4]: ").strip()

        if sub == "1":
            _upload_resume()
        elif sub == "2":
            _resume_review()
        elif sub == "3":
            _jd_match()
        elif sub == "4":
            break
        else:
            print("无效选择。")


def _import_questions():
    """导入面试题流程。"""
    path = input("请输入文件路径（支持 .json / .csv / .txt）：").strip()
    if not path:
        print("路径为空，已取消。")
        return

    try:
        new_questions = import_questions(Path(path))
    except (FileNotFoundError, ValueError) as e:
        print(f"错误：{e}")
        return

    if not new_questions:
        print("文件中没有有效的题目。")
        return

    added, skipped = merge_questions(new_questions)
    print(f"解析到 {len(new_questions)} 道题：新增 {added} 道，跳过重复 {skipped} 道。")

    if added > 0:
        print("正在重建向量索引...")
        rebuild_index()
        print("向量索引已更新。")


def _resume_review():
    """简历点评流程：选择简历 → 诊断报告 → 提取技能 → 可选导出。"""
    user_id = get_or_create_user_id()
    if not user_id:
        print("已取消。")
        return

    result = _get_or_upload_resume(user_id)
    if not result:
        return
    resume_id, resume_text, pdf_name = result

    print("\n正在分析简历...")
    report = analyze_resume(resume_text)
    print("\n" + "=" * 50)
    print("简历诊断报告")
    print("=" * 50)
    print(report)

    save_analyze_report(user_id, resume_id, report)

    print("\n正在提取技能清单...")
    skills = extract_skills(resume_text)
    if skills:
        print(f"识别到技能: {', '.join(skills)}")
        save_skills(user_id, resume_id, skills)
        print(f"技能清单已保存。")
    else:
        print("未能提取到技能信息。")

    export = input("\n导出诊断报告为 Markdown？(Y/n)：").strip().lower()
    if export != "n":
        md_path = export_resume_report(user_id, report, skills, pdf_name)
        print(f"报告已导出: {md_path}")


def _jd_match():
    """岗位匹配分析：选择简历 + JD 文本 → 匹配度 + 建议。"""
    user_id = get_or_create_user_id()
    if not user_id:
        print("已取消。")
        return

    result = _get_or_upload_resume(user_id)
    if not result:
        return
    _resume_id, resume_text, pdf_name = result

    # 3. 输入 JD 文本（多行，空行结束）
    print("\n请输入岗位描述（JD），输入完毕后按回车发送：")
    jd_lines = []
    while True:
        line = input()
        if line.strip() == "" and jd_lines:
            break
        jd_lines.append(line)

    jd_text = "\n".join(jd_lines)
    if not jd_text.strip():
        print("JD 内容为空，已取消。")
        return

    # 4. 匹配分析
    print("\n正在分析岗位匹配度...")
    report = analyze_jd_match(resume_text, jd_text)
    print("\n" + "=" * 50)
    print("岗位匹配分析报告")
    print("=" * 50)
    print(report)

    # 5. 导出报告
    export = input("\n导出匹配报告为 Markdown？(Y/n)：").strip().lower()
    if export != "n":
        md_path = export_jd_match_report(user_id, report, pdf_name)
        print(f"报告已导出: {md_path}")


def _resume_question():
    """简历场景出题：读取技能清单 → RAG检索题库 → LLM生成场景题。"""
    # 1. 选择用户
    user_id = get_or_create_user_id()
    if not user_id:
        print("已取消。")
        return

    # 2. 选择简历
    result = _get_or_upload_resume(user_id)
    if not result:
        return
    resume_id, _resume_text, _pdf_name = result

    # 3. 加载技能清单
    skills = load_skills(user_id, resume_id)
    if not skills:
        print(f"该简历暂无技能清单，请先进行简历诊断（菜单 2）。")
        return

    print(f"\n已加载技能清单: {', '.join(skills)}")

    # 3. 为每个技能检索题库 + LLM 生成场景题
    num = input("每个技能生成几道题？（默认 1）：").strip()
    num = int(num) if num else 1

    print(f"\n正在为 {len(skills)} 个技能生成场景题（每个 {num} 道）...\n")

    all_questions = []  # (skill, question, reference)
    llm = get_llm(temperature=0.7)

    for skill in skills:
        # RAG 检索相关题目
        docs = retrieve(skill, k=3)
        ref_text = "\n".join(
            f"- {d.page_content}（要点：{d.metadata.get('answer_points', '')}）"
            for d in docs
        )

        prompt = f"""你是一位资深技术面试官。候选人掌握的技能：{skill}

以下是题库中与该技能相关的参考题目：
{ref_text}

请基于以上参考题目，生成 {num} 道结合实际项目场景的面试题。
要求：
- 考察 {skill} 在真实业务场景中的应用
- 需要候选人结合项目经验作答
- 每题一行，格式：1. xxx

只输出题目列表。"""
        response = llm.invoke(prompt)
        questions = [
            line.strip()
            for line in response.content.strip().split("\n")
            if line.strip() and line.strip()[0].isdigit()
        ]
        for q in questions:
            # 去掉编号前缀
            clean = q.split(".", 1)[-1].strip() if "." in q else q
            all_questions.append((skill, clean, ref_text))

    if not all_questions:
        print("未能生成任何题目。")
        return

    # 4. 展示题目
    print("=" * 50)
    print(f"共生成 {len(all_questions)} 道场景题")
    print("=" * 50)
    for i, (skill, q, _) in enumerate(all_questions, 1):
        print(f"\n[{skill}] {i}. {q}")

    # 5. 导出题目
    export = input("\n导出场景题为 Markdown？(Y/n)：").strip().lower()
    if export != "n":
        export_list = [(skill, q) for skill, q, _ in all_questions]
        md_path = export_scenario_questions(export_list, user_id)
        print(f"题目已导出: {md_path}")

    # 6. 选择是否进入练习
    practice = input("\n用这些题目开始面试练习？(y/N)：").strip().lower()
    if practice != "y":
        return

    history = ConversationHistory()
    questions_list = []
    for i, (skill, question, reference) in enumerate(all_questions, 1):
        history.add_question(question, reference)
        questions_list.append({"question": question, "answer_points": reference, "skill": skill})

        print(f"\n{'=' * 50}")
        print(f"第 {i}/{len(all_questions)} 题 [{skill}]：{question}")
        print(f"{'=' * 50}")

        answer = input("你的回答：\n> ")
        history.set_answer(answer)

        score, feedback = score_answer(question, answer, reference)
        history.set_score(score, feedback)
        print(f"\n[评分] {score}/10")
        print(f"[反馈] {feedback}")

    print("\n" + "=" * 50)
    print("练习结束，正在生成报告...")
    report = generate_report(history)
    print(report)

    from src.user.manager import save_interview
    records = [
        {"question": r.question, "answer_points": r.answer_points,
         "answer": r.answer, "score": r.score, "feedback": r.feedback}
        for r in history.records
    ]
    sid = save_interview(user_id, "resume_scenario", questions_list, records, report)
    print(f"\n本次练习已保存（session #{sid}）")


def _print_delivery_table(records):
    """打印投递记录表格。"""
    if not records:
        print("暂无记录。")
        return
    print(f"\n{'序号':<6}{'公司名称':<16}{'状态':<10}{'投递网址':<40}{'投递时间'}")
    print("-" * 90)
    for r in records:
        url = (r["job_url"][:37] + "...") if r["job_url"] and len(r["job_url"]) > 40 else (r["job_url"] or "")
        print(f"{r['id']:<6}{r['company_name']:<16}{r['status']:<10}{url:<40}{r['apply_date']}")


def _delivery_management():
    """投递记录管理 — CLI 增删改查。"""
    user_id = get_or_create_user_id()
    if not user_id:
        print("已取消。")
        return

    while True:
        print(f"\n--- 投递记录管理 [{user_id}] ---")
        print("1. 查看记录")
        print("2. 新增记录")
        print("3. 修改记录")
        print("4. 删除记录")
        print("5. 统计概览")
        print("6. 从 JSON 导入")
        print("7. 返回主菜单")

        sub = input("\n请选择 [1-7]: ").strip()

        if sub == "1":
            print("\n筛选状态（留空显示全部）：")
            for i, s in enumerate(DELIVERY_STATUSES, 1):
                print(f"  {i}. {s}")
            sf = input("输入状态名称或序号：").strip()
            if sf.isdigit() and 1 <= int(sf) <= len(DELIVERY_STATUSES):
                sf = DELIVERY_STATUSES[int(sf) - 1]
            records = list_records(user_id, status_filter=sf)
            print(f"\n共 {len(records)} 条记录：")
            _print_delivery_table(records)

        elif sub == "2":
            company = input("公司名称：").strip()
            if not company:
                print("公司名称不能为空。")
                continue
            print("状态选项：", " / ".join(DELIVERY_STATUSES))
            status = input(f"状态（默认 已投递）：").strip() or "已投递"
            job_url = input("投递网址（可留空）：").strip()
            apply_date = input("投递日期 YYYY-MM-DD（默认今天）：").strip()
            rid = add_record(user_id, company, status, job_url, apply_date)
            print(f"已新增记录 #{rid}")

        elif sub == "3":
            rid = input("输入要修改的记录序号：").strip()
            if not rid.isdigit():
                print("无效序号。")
                continue
            rid = int(rid)
            r = get_record(user_id, rid)
            if not r:
                print(f"记录 #{rid} 不存在。")
                continue
            print(f"\n当前：{r['company_name']} | {r['status']} | {r['apply_date']}")
            print("（留空则不修改）")
            company = input(f"公司名称 [{r['company_name']}]：").strip()
            print("状态选项：", " / ".join(DELIVERY_STATUSES))
            status = input(f"状态 [{r['status']}]：").strip()
            job_url = input(f"投递网址 [{r['job_url'] or ''}]：").strip()
            apply_date = input(f"投递日期 [{r['apply_date']}]：").strip()

            fields = {}
            if company:
                fields["company_name"] = company
            if status:
                fields["status"] = status
            if job_url:
                fields["job_url"] = job_url
            if apply_date:
                fields["apply_date"] = apply_date

            if not fields:
                print("未修改。")
                continue
            if update_record(user_id, rid, **fields):
                print(f"记录 #{rid} 已更新。")
            else:
                print(f"记录 #{rid} 不存在。")

        elif sub == "4":
            rid = input("输入要删除的记录序号：").strip()
            if not rid.isdigit():
                print("无效序号。")
                continue
            confirm = input(f"确认删除 #{rid}？(y/N)：").strip().lower()
            if confirm != "y":
                print("已取消。")
                continue
            if delete_record(user_id, int(rid)):
                print(f"记录 #{rid} 已删除。")
            else:
                print(f"记录 #{rid} 不存在。")

        elif sub == "5":
            stats = get_stats(user_id)
            print(f"\n投递统计（共 {stats['total']} 条）")
            print("-" * 30)
            for status, count in stats["by_status"].items():
                print(f"  {status}: {count}")

        elif sub == "6":
            path = input("输入 JSON 文件路径：").strip()
            if not path:
                print("路径为空，已取消。")
                continue
            try:
                count = import_from_json(user_id, path)
                print(f"成功导入 {count} 条记录。")
            except Exception as e:
                print(f"导入失败: {e}")

        elif sub == "7":
            break
        else:
            print("无效选择。")


def _run_cli():
    print("=== Interview Copilot ===")
    print("1. 开始面试（八股）")
    print("2. 简历管理")
    print("3. 退出")
    print("4. 导入面试题")
    print("5. 简历场景出题")
    print("6. 投递记录管理")

    choice = input("\n请选择功能 [1-6]: ").strip()

    if choice == "1":
        user_id = get_or_create_user_id()
        if not user_id:
            print("已取消。")
            return
        num = int(input("题目数量（默认 5）：").strip() or "5")
        difficulty = input("难度 easy/medium/hard（默认 medium）：").strip() or "medium"
        run_interview(num_questions=num, difficulty=difficulty, user_id=user_id)
    elif choice == "2":
        _resume_management()
    elif choice == "3":
        print("再见！")
        sys.exit(0)
    elif choice == "4":
        _import_questions()
    elif choice == "5":
        _resume_question()
    elif choice == "6":
        _delivery_management()
    else:
        print("无效选择。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Interview Copilot")
    parser.add_argument("--cli", action="store_true", help="使用 CLI 模式（默认启动 Web）")
    args = parser.parse_args()

    if args.cli:
        _run_cli()
    else:
        _run_web()
