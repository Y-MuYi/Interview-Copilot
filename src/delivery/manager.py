"""投递记录管理 — 基于 JSON 文件的增删改查。"""

import json
from datetime import datetime, date as _date
from pathlib import Path

from src.db.models import DELIVERY_STATUSES, normalize_status

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "users"


def _get_delivery_path(user_id: str) -> Path:
    return DATA_DIR / user_id / "delivery.json"


def _load_records(user_id: str) -> list[dict]:
    path = _get_delivery_path(user_id)
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _save_records(user_id: str, records: list[dict]) -> None:
    path = _get_delivery_path(user_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def _next_id(records: list[dict]) -> int:
    return max((r["id"] for r in records), default=0) + 1


def add_record(user_id: str, company_name: str, status: str = "已投递",
               job_url: str = "", apply_date: str = "") -> int:
    """新增投递记录，返回 ID。"""
    if not apply_date:
        apply_date = _date.today().isoformat()
    status = normalize_status(status)

    records = _load_records(user_id)
    rid = _next_id(records)
    now = datetime.now().isoformat()
    records.append({
        "id": rid,
        "company_name": company_name,
        "status": status,
        "job_url": job_url,
        "apply_date": apply_date,
        "created_at": now,
        "updated_at": now,
    })
    _save_records(user_id, records)
    return rid


def list_records(user_id: str, status_filter: str = "") -> list[dict]:
    """列出投递记录，可按状态筛选。"""
    records = _load_records(user_id)
    if status_filter:
        records = [r for r in records if r["status"] == status_filter]
    return records


def get_record(user_id: str, record_id: int) -> dict | None:
    for r in _load_records(user_id):
        if r["id"] == record_id:
            return r
    return None


def update_record(user_id: str, record_id: int, **fields) -> bool:
    """更新投递记录字段，返回是否成功。"""
    records = _load_records(user_id)
    if "status" in fields:
        fields["status"] = normalize_status(fields["status"])
    fields["updated_at"] = datetime.now().isoformat()

    for r in records:
        if r["id"] == record_id:
            for k, v in fields.items():
                if v is not None:
                    r[k] = v
            _save_records(user_id, records)
            return True
    return False


def delete_record(user_id: str, record_id: int) -> bool:
    """删除投递记录，返回是否成功。"""
    records = _load_records(user_id)
    new_records = [r for r in records if r["id"] != record_id]
    if len(new_records) == len(records):
        return False
    _save_records(user_id, new_records)
    return True


def get_stats(user_id: str) -> dict:
    """返回投递统计：总数 + 各状态计数。"""
    records = _load_records(user_id)
    stats: dict[str, int] = {}
    for r in records:
        stats[r["status"]] = stats.get(r["status"], 0) + 1
    return {"total": len(records), "by_status": stats}


def import_from_json(user_id: str, json_path: str) -> int:
    """从 JSON 文件导入投递记录，返回导入条数。"""
    path = Path(json_path)
    if not path.exists():
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        return 0

    records = _load_records(user_id)
    max_id = max((r["id"] for r in records), default=0)
    count = 0
    for item in data:
        max_id += 1
        now = datetime.now().isoformat()
        records.append({
            "id": max_id,
            "company_name": item.get("company_name", ""),
            "status": normalize_status(item.get("status", "未投递")),
            "job_url": item.get("job_url", ""),
            "apply_date": item.get("apply_date", ""),
            "created_at": item.get("created_at", now),
            "updated_at": now,
        })
        count += 1
    _save_records(user_id, records)
    return count
