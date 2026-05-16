"""简历管理接口（支持多份简历）。"""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, UploadFile, File
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from src.resume.analyzer import (
    extract_text_from_pdf, analyze_resume, extract_skills, analyze_jd_match,
    stream_analyze_resume, stream_analyze_jd_match,
)
from src.user.manager import (
    save_resume, list_resumes, load_resume, get_resume_meta,
    save_skills, load_skills, save_analyze_report, load_analyze_report,
)

router = APIRouter()


@router.post("/upload")
async def api_upload_resume(user_id: str, file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        return {"error": "仅支持 PDF 文件"}

    content = await file.read()
    tmp = NamedTemporaryFile(suffix=".pdf", delete=False)
    tmp.write(content)
    tmp.close()

    try:
        resume_text = extract_text_from_pdf(tmp.path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)

    if not resume_text.strip():
        return {"error": "未提取到任何文本内容"}

    resume_id = save_resume(user_id, resume_text, file.filename)
    return {"resume_id": resume_id, "pdf_name": file.filename, "text_length": len(resume_text)}


@router.get("/{user_id}")
def api_list_resumes(user_id: str):
    resumes = list_resumes(user_id)
    return {"resumes": resumes}


@router.get("/{user_id}/{resume_id}")
def api_get_resume(user_id: str, resume_id: str):
    meta = get_resume_meta(user_id, resume_id)
    if not meta:
        return {"error": "简历不存在"}
    report = load_analyze_report(user_id, resume_id)
    skills = load_skills(user_id, resume_id)
    return {**meta, "has_report": bool(report), "skills": skills}


@router.post("/{user_id}/{resume_id}/analyze")
def api_analyze_resume(user_id: str, resume_id: str):
    # 先检查是否已有报告
    existing_report = load_analyze_report(user_id, resume_id)
    existing_skills = load_skills(user_id, resume_id)
    if existing_report:
        return {"report": existing_report, "skills": existing_skills, "cached": True}

    resume_text = load_resume(user_id, resume_id)
    if resume_text is None:
        return {"error": "简历不存在"}

    def event_stream():
        report_parts = []
        for chunk in stream_analyze_resume(resume_text):
            report_parts.append(chunk)
            yield f"data: {json.dumps({'chunk': chunk}, ensure_ascii=False)}\n\n"

        full_report = "".join(report_parts)
        save_analyze_report(user_id, resume_id, full_report)

        skills = extract_skills(resume_text)
        if skills:
            save_skills(user_id, resume_id, skills)

        yield f"data: {json.dumps({'done': True, 'skills': skills}, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/{user_id}/{resume_id}/report")
def api_get_report(user_id: str, resume_id: str):
    report = load_analyze_report(user_id, resume_id)
    if report is None:
        return {"error": "尚未生成诊断报告"}
    return {"report": report}


@router.get("/{user_id}/{resume_id}/report/download")
def api_download_report(user_id: str, resume_id: str):
    from pathlib import Path
    from src.user.manager import USERS_DIR
    path = USERS_DIR / user_id / "resumes" / resume_id / "analyze_report.md"
    if not path.exists():
        return {"error": "尚未生成诊断报告"}
    meta = get_resume_meta(user_id, resume_id)
    filename = f"{(meta or {}).get('pdf_name', resume_id).replace('.pdf', '')}_诊断报告.md"
    return FileResponse(path, filename=filename, media_type="text/markdown")


class JdMatchBody(BaseModel):
    jd_text: str


@router.post("/{user_id}/{resume_id}/jd-match")
def api_jd_match(user_id: str, resume_id: str, body: JdMatchBody):
    resume_text = load_resume(user_id, resume_id)
    if resume_text is None:
        return {"error": "简历不存在"}

    if not body.jd_text.strip():
        return {"error": "JD 内容不能为空"}

    def event_stream():
        for chunk in stream_analyze_jd_match(resume_text, body.jd_text):
            yield f"data: {json.dumps({'chunk': chunk}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
