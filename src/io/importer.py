"""面试题导入：支持 JSON / CSV / TXT 格式。"""

import csv
import json
from pathlib import Path

from src.rag.knowledge_base import build_vectorstore, load_questions

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "questions.json"

VALID_DIFFICULTIES = {"easy", "medium", "hard"}
DEFAULT_QUESTION = {
    "answer_points": "",
    "tags": "",
    "difficulty": "medium",
    "source": "import",
}


def _normalize(record: dict) -> dict | None:
    """校验并规范一条题目记录，question 为空则返回 None。"""
    question = (record.get("question") or "").strip()
    if not question:
        return None

    difficulty = (record.get("difficulty") or "medium").strip().lower()
    if difficulty not in VALID_DIFFICULTIES:
        difficulty = "medium"

    return {
        "question": question,
        "answer_points": (record.get("answer_points") or "").strip(),
        "tags": (record.get("tags") or "").strip(),
        "difficulty": difficulty,
        "source": (record.get("source") or "import").strip(),
    }


def _parse_json(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("JSON 文件应为数组格式")
    return data


def _parse_csv(path: Path) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows


def _parse_txt(path: Path) -> list[dict]:
    questions = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            questions.append({"question": line})
    return questions


def import_questions(file_path: Path) -> list[dict]:
    """解析导入文件，返回合法的题目列表。"""
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"文件不存在: {file_path}")

    ext = file_path.suffix.lower()
    if ext == ".json":
        raw = _parse_json(file_path)
    elif ext == ".csv":
        raw = _parse_csv(file_path)
    elif ext == ".txt":
        raw = _parse_txt(file_path)
    else:
        raise ValueError(f"不支持的文件格式: {ext}（支持 .json / .csv / .txt）")

    result = []
    for record in raw:
        q = _normalize(record)
        if q:
            result.append(q)
    return result


def merge_questions(new_questions: list[dict]) -> tuple[int, int]:
    """将新题目合并到 questions.json，按 question 字段去重。

    返回 (新增数量, 跳过重复数量)。
    """
    existing = load_questions(DATA_PATH)
    existing_questions = {q["question"] for q in existing}

    added, skipped = 0, 0
    for q in new_questions:
        if q["question"] in existing_questions:
            skipped += 1
        else:
            existing.append(q)
            existing_questions.add(q["question"])
            added += 1

    if added > 0:
        DATA_PATH.write_text(
            json.dumps(existing, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return added, skipped


def rebuild_index() -> None:
    """重建向量索引。"""
    questions = load_questions(DATA_PATH)
    if questions:
        build_vectorstore(questions)
