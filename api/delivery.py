"""投递记录管理接口。"""

from fastapi import APIRouter
from pydantic import BaseModel

from src.delivery.manager import (
    add_record, list_records, update_record, delete_record,
    get_stats, import_from_json,
)

router = APIRouter()


@router.get("/{user_id}")
def api_list_records(user_id: str, status: str = ""):
    records = list_records(user_id, status_filter=status)
    return {"records": records, "total": len(records)}


class AddBody(BaseModel):
    company_name: str
    status: str = "已投递"
    job_url: str = ""
    apply_date: str = ""


@router.post("/{user_id}")
def api_add_record(user_id: str, body: AddBody):
    rid = add_record(user_id, body.company_name, body.status, body.job_url, body.apply_date)
    return {"id": rid}


@router.put("/{user_id}/{rid}")
def api_update_record(user_id: str, rid: int, fields: dict):
    if update_record(user_id, rid, **fields):
        return {"success": True}
    return {"error": "记录不存在"}


@router.delete("/{user_id}/{rid}")
def api_delete_record(user_id: str, rid: int):
    if delete_record(user_id, rid):
        return {"success": True}
    return {"error": "记录不存在"}


@router.get("/{user_id}/stats")
def api_get_stats(user_id: str):
    return get_stats(user_id)


class ImportBody(BaseModel):
    json_path: str


@router.post("/{user_id}/import")
def api_import_records(user_id: str, body: ImportBody):
    count = import_from_json(user_id, body.json_path)
    return {"imported": count}
