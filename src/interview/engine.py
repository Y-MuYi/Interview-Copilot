"""面试模拟引擎。"""

import random
import re

from src.core.llm_client import get_llm
from src.core.prompts import SCORING_TEMPLATE, REPORT_TEMPLATE
from src.core.history import ConversationHistory
from src.rag.knowledge_base import load_questions


def generate_question(role: str = "", difficulty: str = "medium") -> tuple[str, str]:
    """从题库随机抽取一道面试题，返回 (题目, 参考答案要点)。"""
    questions = load_questions()

    if difficulty and difficulty != "all":
        filtered = [q for q in questions if q.get("difficulty") == difficulty]
        if filtered:
            questions = filtered

    if not questions:
        return "", ""

    q = random.choice(questions)
    return q["question"], q.get("answer_points", "")


# random.sample() 无放回抽样，一次抽好 N 道题，天然不重复
def generate_questions(n: int, difficulty: str = "medium") -> list[dict]:
    """从题库无放回抽取 n 道题，返回 [{"question": ..., "answer_points": ...}, ...]。
    题库不足时返回全部可用题目。"""
    questions = load_questions()

    if difficulty and difficulty != "all":
        filtered = [q for q in questions if q.get("difficulty") == difficulty]
        if filtered:
            questions = filtered

    if not questions:
        return []

    sampled = random.sample(questions, min(n, len(questions)))
    return [{"question": q["question"], "answer_points": q.get("answer_points", "")} for q in sampled]


def _parse_score(text: str) -> float:
    """从 LLM 输出中解析综合得分。"""
    match = re.search(r"综合得分[：:]\s*(\d+(?:\.\d+)?)", text)
    if match:
        return min(10.0, max(0.0, float(match.group(1))))
    # 尝试匹配各维度分数取加权平均
    weights = {"准确性": 0.4, "完整性": 0.3, "表达清晰": 0.3}
    weighted_sum = 0.0
    found = False
    for dim, w in weights.items():
        m = re.search(rf"{dim}[：:]\s*(\d+(?:\.\d+)?)", text)
        if m:
            weighted_sum += float(m.group(1)) * w
            found = True
    if found:
        return min(10.0, max(0.0, round(weighted_sum, 1)))
    return 5.0


def score_answer(question: str, answer: str, reference: str = "") -> tuple[float, str]:
    """对回答评分，返回 (分数, 反馈)。"""
    llm = get_llm(temperature=0.3)
    prompt = SCORING_TEMPLATE.format(
        question=question, answer=answer, reference=reference
    )
    response = llm.invoke(prompt)
    feedback = response.content.strip()
    score = _parse_score(feedback)
    return score, feedback


def stream_score_answer(question: str, answer: str, reference: str = ""):
    """流式评分，yield 文本块。最后一个 chunk 额外附带 {"score": X}。"""
    llm = get_llm(temperature=0.3)
    prompt = SCORING_TEMPLATE.format(
        question=question, answer=answer, reference=reference
    )
    full_text = ""
    for chunk in llm.stream(prompt):
        if chunk.content:
            full_text += chunk.content
            yield chunk.content

    score = _parse_score(full_text)
    yield {"score": score}


def stream_generate_report(history: ConversationHistory):
    """流式生成综合报告，逐 token yield 文本块。"""
    llm = get_llm(temperature=0.3)
    prompt = REPORT_TEMPLATE.format(qa_records=history.to_text())
    for chunk in llm.stream(prompt):
        if chunk.content:
            yield chunk.content


def generate_report(history: ConversationHistory) -> str:
    """生成综合面试报告。"""
    llm = get_llm(temperature=0.3)
    prompt = REPORT_TEMPLATE.format(qa_records=history.to_text())
    response = llm.invoke(prompt)
    return response.content.strip()


def run_interview(num_questions: int = 5, role: str = "", difficulty: str = "medium", user_id: str = ""):
    """运行完整面试流程。"""
    history = ConversationHistory()

    questions = generate_questions(num_questions, difficulty=difficulty)
    if not questions:
        print("题库为空，请先导入题目。")
        return

    for i, q in enumerate(questions):
        question = q["question"]
        reference = q.get("answer_points", "")
        history.add_question(question)

        print(f"\n{'='*50}")
        print(f"第 {i+1}/{num_questions} 题：{question}")
        print(f"{'='*50}")

        answer = input("你的回答：\n> ")
        history.set_answer(answer)

        score, feedback = score_answer(question, answer, reference)
        history.set_score(score, feedback)
        print(f"\n[评分] {score}/10")
        print(f"[反馈] {feedback}")

    print("\n\n" + "=" * 50)
    print("面试结束，正在生成报告...")
    report = generate_report(history)
    print(report)

    if user_id:
        from src.user.manager import save_interview
        records = [
            {"question": r.question, "answer_points": r.answer_points,
             "answer": r.answer, "score": r.score, "feedback": r.feedback}
            for r in history.records
        ]
        sid = save_interview(user_id, "interview", questions, records, report)
        print(f"\n本次练习已保存（session #{sid}）")
