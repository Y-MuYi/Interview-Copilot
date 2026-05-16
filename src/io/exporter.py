"""简历诊断报告导出为 Markdown。"""

from datetime import datetime
from pathlib import Path

from src.user.manager import USERS_DIR


def export_resume_report(
    user_id: str, report: str, skills: list[str], pdf_name: str = ""
) -> Path:
    """将简历诊断报告导出为 Markdown 文件，返回保存路径。"""
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")

    lines = [
        f"# 简历诊断报告",
        "",
        f"- **用户**: {user_id}",
        f"- **来源**: {pdf_name or '未知'}",
        f"- **时间**: {now.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "---",
        "",
        "## 诊断报告",
        "",
        report,
        "",
        "---",
        "",
        "## 技能清单",
        "",
    ]
    if skills:
        for s in skills:
            lines.append(f"- {s}")
    else:
        lines.append("_未提取到技能信息_")

    lines.append("")

    reports_dir = USERS_DIR / user_id / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    path = reports_dir / f"{timestamp}_resume_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


EXPORT_DIR = Path(__file__).resolve().parents[2] / "data" / "exports"


def export_scenario_questions(
    questions: list[tuple[str, str]], user_id: str
) -> Path:
    """将场景题导出为 Markdown 文件，返回保存路径。"""
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")

    lines = [
        "# 简历场景面试题",
        "",
        f"- **用户**: {user_id}",
        f"- **时间**: {now.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **题数**: {len(questions)}",
        "",
        "---",
        "",
    ]

    for i, (skill, question) in enumerate(questions, 1):
        lines.append(f"### {i}. [{skill}]")
        lines.append("")
        lines.append(question)
        lines.append("")

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / f"{timestamp}_scenario_questions.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def export_jd_match_report(
    user_id: str, report: str, pdf_name: str = ""
) -> Path:
    """将 JD 岗位匹配报告导出为 Markdown 文件，返回保存路径。"""
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")

    lines = [
        f"# 岗位匹配分析报告",
        "",
        f"- **用户**: {user_id}",
        f"- **来源**: {pdf_name or '未知'}",
        f"- **时间**: {now.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "---",
        "",
        "## 匹配分析结果",
        "",
        report,
        "",
    ]

    reports_dir = USERS_DIR / user_id / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    path = reports_dir / f"{timestamp}_jd_match.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
