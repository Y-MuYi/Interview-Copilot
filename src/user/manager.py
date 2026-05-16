"""用户 ID 管理与简历持久化（支持多份简历）。"""

import json
import uuid
from datetime import datetime
from pathlib import Path

USERS_DIR = Path(__file__).resolve().parents[2] / "data" / "users"


def list_users() -> list[str]:
    """列出已有用户 ID。"""
    if not USERS_DIR.exists():
        return []
    return sorted(
        d.name for d in USERS_DIR.iterdir() if d.is_dir() and (d / "config.json").exists()
    )


def get_or_create_user_id() -> str | None:
    """CLI 交互：选择已有用户或创建新用户。返回 user_id 或 None（取消）。"""
    existing = list_users()

    if existing:
        print("\n已有用户：")
        for i, uid in enumerate(existing, 1):
            print(f"  {i}. {uid}")
        print(f"  {len(existing) + 1}. 新建用户")
        print(f"  0. 取消")

        choice = input("请选择：").strip()
        if choice == "0" or not choice:
            return None
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(existing):
                return existing[idx - 1]

    uid = input("请输入用户 ID（如姓名拼音）：").strip()
    if not uid:
        return None

    user_dir = USERS_DIR / uid
    user_dir.mkdir(parents=True, exist_ok=True)

    config = {"user_id": uid, "created_at": datetime.now().isoformat()}
    (user_dir / "config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return uid


def _ensure_user_dir(user_id: str) -> Path:
    user_dir = USERS_DIR / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    (user_dir / "resumes").mkdir(exist_ok=True)
    (user_dir / "interviews").mkdir(exist_ok=True)
    return user_dir


# --- 简历（多份） ---


def save_resume(user_id: str, resume_text: str, pdf_name: str = "") -> str:
    """保存简历，返回 resume_id。"""
    _ensure_user_dir(user_id)
    resume_id = uuid.uuid4().hex[:8]
    resume_dir = USERS_DIR / user_id / "resumes" / resume_id
    resume_dir.mkdir(parents=True, exist_ok=True)

    (resume_dir / "resume.txt").write_text(resume_text, encoding="utf-8")
    meta = {
        "resume_id": resume_id,
        "pdf_name": pdf_name,
        "uploaded_at": datetime.now().isoformat(),
    }
    (resume_dir / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return resume_id


def list_resumes(user_id: str) -> list[dict]:
    """列出用户所有简历的元信息。"""
    resumes_dir = USERS_DIR / user_id / "resumes"
    if not resumes_dir.exists():
        return []
    result = []
    for d in sorted(resumes_dir.iterdir()):
        meta_path = d / "meta.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            text = load_resume(user_id, meta["resume_id"])
            meta["text_length"] = len(text) if text else 0
            result.append(meta)
    return result


def load_resume(user_id: str, resume_id: str) -> str | None:
    """加载指定简历的文本。"""
    path = USERS_DIR / user_id / "resumes" / resume_id / "resume.txt"
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


def get_resume_meta(user_id: str, resume_id: str) -> dict | None:
    """获取指定简历的元信息。"""
    path = USERS_DIR / user_id / "resumes" / resume_id / "meta.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_skills(user_id: str, resume_id: str, skills: list[str]) -> None:
    """保存技能清单到指定简历目录。"""
    resume_dir = USERS_DIR / user_id / "resumes" / resume_id
    resume_dir.mkdir(parents=True, exist_ok=True)
    data = {"skills": skills, "updated_at": datetime.now().isoformat()}
    (resume_dir / "skills.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_skills(user_id: str, resume_id: str) -> list[str]:
    """加载指定简历的技能清单。"""
    path = USERS_DIR / user_id / "resumes" / resume_id / "skills.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("skills", [])


def save_analyze_report(user_id: str, resume_id: str, report: str) -> None:
    """保存简历分析报告。"""
    resume_dir = USERS_DIR / user_id / "resumes" / resume_id
    resume_dir.mkdir(parents=True, exist_ok=True)
    (resume_dir / "analyze_report.md").write_text(report, encoding="utf-8")


def load_analyze_report(user_id: str, resume_id: str) -> str | None:
    """加载已保存的简历分析报告。"""
    path = USERS_DIR / user_id / "resumes" / resume_id / "analyze_report.md"
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


# --- 面试记录 ---


def save_interview(user_id: str, session_type: str, questions: list[dict],
                   records: list[dict], report: str = "") -> str:
    """保存面试会话到 JSON 文件，返回 session_id。"""
    _ensure_user_dir(user_id)
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:4]
    session_dir = USERS_DIR / user_id / "interviews" / session_id
    session_dir.mkdir(parents=True, exist_ok=True)

    scored = [r for r in records if r.get("score") is not None]
    total_score = round(sum(r["score"] for r in scored) / len(scored), 1) if scored else None

    meta = {
        "session_id": session_id,
        "session_type": session_type,
        "started_at": datetime.now().isoformat(),
        "total_questions": len(questions),
        "total_score": total_score,
    }
    (session_dir / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    (session_dir / "questions.json").write_text(
        json.dumps(questions, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    (session_dir / "records.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    if report:
        (session_dir / "report.md").write_text(report, encoding="utf-8")

    return session_id


def list_interviews(user_id: str) -> list[dict]:
    """列出用户所有面试会话的元信息。"""
    interviews_dir = USERS_DIR / user_id / "interviews"
    if not interviews_dir.exists():
        return []
    result = []
    for d in sorted(interviews_dir.iterdir(), reverse=True):
        meta_path = d / "meta.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            result.append(meta)
    return result


def load_interview(user_id: str, session_id: str) -> dict | None:
    """加载指定面试会话的完整数据。"""
    session_dir = USERS_DIR / user_id / "interviews" / session_id
    if not session_dir.exists():
        return None

    data = {}
    for fname in ("meta.json", "questions.json", "records.json"):
        path = session_dir / fname
        if path.exists():
            data[fname.replace(".json", "")] = json.loads(path.read_text(encoding="utf-8"))

    report_path = session_dir / "report.md"
    if report_path.exists():
        data["report"] = report_path.read_text(encoding="utf-8")

    return data
