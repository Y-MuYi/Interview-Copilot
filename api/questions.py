"""题目管理接口。"""

from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, UploadFile, File

from src.io.importer import import_questions, merge_questions, rebuild_index

router = APIRouter()


@router.get("")
def api_list_questions():
    import json
    questions_path = Path(__file__).resolve().parents[1] / "data" / "questions.json"
    if not questions_path.exists():
        return {"questions": [], "total": 0}
    data = json.loads(questions_path.read_text(encoding="utf-8"))
    return {"questions": data, "total": len(data)}


@router.post("/import")
async def api_import_questions(file: UploadFile = File(...)):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in (".json", ".csv", ".txt"):
        return {"error": "仅支持 .json / .csv / .txt 文件"}

    content = await file.read()
    tmp = NamedTemporaryFile(suffix=suffix, delete=False)
    tmp.write(content)
    tmp.close()

    try:
        new_questions = import_questions(Path(tmp.name))
    finally:
        Path(tmp.name).unlink(missing_ok=True)

    if not new_questions:
        return {"error": "文件中没有有效的题目"}

    added, skipped = merge_questions(new_questions)
    if added > 0:
        rebuild_index()

    return {"parsed": len(new_questions), "added": added, "skipped": skipped}
