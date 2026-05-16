"""用户管理接口。"""

import json
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from src.user.manager import USERS_DIR, list_users, get_or_create_user_id

router = APIRouter()


@router.get("")
def api_list_users():
    return list_users()


class CreateBody(BaseModel):
    user_id: str


@router.post("")
def api_create_user(body: CreateBody):
    uid = body.user_id.strip()
    if not uid:
        return {"error": "用户 ID 不能为空"}

    user_dir = USERS_DIR / uid
    if (user_dir / "config.json").exists():
        return {"error": f"用户 {uid} 已存在"}

    user_dir.mkdir(parents=True, exist_ok=True)
    (user_dir / "reports").mkdir(exist_ok=True)
    config = {"user_id": uid, "created_at": datetime.now().isoformat()}
    (user_dir / "config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {"user_id": uid}
