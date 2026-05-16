"""用户 ID 管理与技能清单持久化。"""

import json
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

    # 新建用户
    uid = input("请输入用户 ID（如姓名拼音）：").strip()
    if not uid:
        return None

    user_dir = USERS_DIR / uid
    user_dir.mkdir(parents=True, exist_ok=True)
    (user_dir / "reports").mkdir(exist_ok=True)

    config = {"user_id": uid, "created_at": datetime.now().isoformat()}
    (user_dir / "config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return uid


def save_skills(user_id: str, skills: list[str]) -> None:
    """保存技能清单到用户目录。"""
    user_dir = USERS_DIR / user_id
    user_dir.mkdir(parents=True, exist_ok=True)

    data = {"skills": skills, "updated_at": datetime.now().isoformat()}
    (user_dir / "skills.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_skills(user_id: str) -> list[str]:
    """加载用户已保存的技能清单。"""
    path = USERS_DIR / user_id / "skills.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("skills", [])


def save_resume(user_id: str, resume_text: str, pdf_name: str = "") -> None:
    """保存简历文本到用户目录。"""
    user_dir = USERS_DIR / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    (user_dir / "resume.txt").write_text(resume_text, encoding="utf-8")
    config_path = user_dir / "config.json"
    if config_path.exists():
        config = json.loads(config_path.read_text(encoding="utf-8"))
    else:
        config = {"user_id": user_id, "created_at": datetime.now().isoformat()}
    config["resume_pdf"] = pdf_name
    config["resume_updated_at"] = datetime.now().isoformat()
    config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")


def load_resume(user_id: str) -> str | None:
    """加载用户已保存的简历文本，未上传则返回 None。"""
    path = USERS_DIR / user_id / "resume.txt"
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")
