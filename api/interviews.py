"""面试练习接口。"""

import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.interview.engine import (
    generate_question, generate_questions, score_answer, generate_report,
    stream_score_answer, stream_generate_report,
)
from src.core.history import ConversationHistory, QAPair
from src.core.llm_client import get_llm
from src.rag.knowledge_base import retrieve
from src.user.manager import load_skills, save_interview

router = APIRouter()

# 内存中存储进行中的面试会话
_sessions: dict[int, dict] = {}
_next_sid = 1


class StartBody(BaseModel):
    user_id: str
    num_questions: int = 5
    difficulty: str = "medium"


@router.post("/start")
def api_start_interview(body: StartBody):
    global _next_sid
    questions = generate_questions(body.num_questions, difficulty=body.difficulty)

    sid = _next_sid
    _next_sid += 1
    _sessions[sid] = {
        "user_id": body.user_id,
        "questions": questions,
        "current": 0,
        "history": ConversationHistory(),
        "difficulty": body.difficulty,
        "scenario_mode": False,
    }

    first = questions[0] if questions else {}
    return {
        "session_id": sid,
        "total": len(questions),
        "current_index": 0,
        "question": first.get("question", ""),
        "answer_points": first.get("answer_points", ""),
        "done": len(questions) == 0,
    }


class AnswerBody(BaseModel):
    answer: str


@router.post("/{sid}/answer")
def api_submit_answer(sid: int, body: AnswerBody):
    session = _sessions.get(sid)
    if not session:
        return {"error": "会话不存在或已结束"}

    questions = session["questions"]
    idx = session["current"]

    if idx >= len(questions):
        return {"error": "所有题目已完成"}

    q_data = questions[idx]
    question = q_data["question"]
    reference = q_data.get("answer_points", "")

    session["history"].add_question(question, reference)
    session["history"].set_answer(body.answer)

    next_idx = idx + 1
    done = next_idx >= len(questions)

    if not done:
        next_q = questions[next_idx]
        next_question = next_q.get("question", "")
        next_answer_points = next_q.get("answer_points", "")

    def event_stream():
        score = 5.0
        feedback_parts = []

        # 流式评分
        for item in stream_score_answer(question, body.answer, reference):
            if isinstance(item, dict) and "score" in item:
                score = item["score"]
            else:
                feedback_parts.append(item)
                yield f"data: {json.dumps({'chunk': item}, ensure_ascii=False)}\n\n"

        session["history"].set_score(score, "".join(feedback_parts))

        if not done:
            session["current"] = next_idx
            yield f"data: {json.dumps({'score': score, 'next_question': next_question, 'next_answer_points': next_answer_points, 'done': False}, ensure_ascii=False)}\n\n"
        else:
            # 流式生成报告
            report_parts = []
            for chunk in stream_generate_report(session["history"]):
                report_parts.append(chunk)
                yield f"data: {json.dumps({'report_chunk': chunk}, ensure_ascii=False)}\n\n"

            full_report = "".join(report_parts)

            # 保存到 JSON 文件
            try:
                records = [
                    {
                        "question": r.question,
                        "answer_points": r.answer_points,
                        "answer": r.answer,
                        "score": r.score,
                        "feedback": r.feedback,
                    }
                    for r in session["history"].records
                ]
                saved_id = save_interview(
                    session["user_id"],
                    "resume_scenario" if session.get("scenario_mode") else "interview",
                    session["questions"],
                    records,
                    full_report,
                )
            except Exception:
                saved_id = None

            yield f"data: {json.dumps({'score': score, 'done': True, 'session_id': saved_id}, ensure_ascii=False)}\n\n"
            del _sessions[sid]

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/{sid}/report")
def api_get_report(sid: int):
    session = _sessions.get(sid)
    if not session:
        return {"error": "会话不存在或已结束"}
    report = generate_report(session["history"])
    return {"report": report}


class ScenarioBody(BaseModel):
    user_id: str
    resume_id: str
    num_per_skill: int = 1


@router.post("/scenario")
def api_scenario_questions(body: ScenarioBody):
    skills = load_skills(body.user_id, body.resume_id)
    if not skills:
        return {"error": "该简历暂无技能清单，请先进行简历诊断"}

    all_questions = []
    llm = get_llm(temperature=0.7)

    for skill in skills:
        docs = retrieve(skill, k=3)
        ref_text = "\n".join(
            f"- {d.page_content}（要点：{d.metadata.get('answer_points', '')}）"
            for d in docs
        )

        prompt = f"""你是一位资深技术面试官。候选人掌握的技能：{skill}

以下是题库中与该技能相关的参考题目：
{ref_text}

请基于以上参考题目，生成 {body.num_per_skill} 道结合实际项目场景的面试题。
要求：
- 考察 {skill} 在真实业务场景中的应用
- 需要候选人结合项目经验作答
- 每题一行，格式：1. xxx

只输出题目列表。"""
        response = llm.invoke(prompt)
        questions = [
            line.strip()
            for line in response.content.strip().split("\n")
            if line.strip() and line.strip()[0].isdigit()
        ]
        for q in questions:
            clean = q.split(".", 1)[-1].strip() if "." in q else q
            all_questions.append({"skill": skill, "question": clean, "answer_points": ref_text})

    return {"skills": skills, "questions": all_questions}


class ScenarioStartBody(BaseModel):
    user_id: str
    questions: list[dict]


@router.post("/scenario/start")
def api_start_scenario(body: ScenarioStartBody):
    global _next_sid
    if not body.questions:
        return {"error": "没有题目"}

    sid = _next_sid
    _next_sid += 1
    _sessions[sid] = {
        "user_id": body.user_id,
        "questions": body.questions,
        "current": 0,
        "history": ConversationHistory(),
        "scenario_mode": True,
    }

    first = body.questions[0]
    return {
        "session_id": sid,
        "total": len(body.questions),
        "current_index": 0,
        "question": first.get("question", ""),
        "answer_points": first.get("answer_points", ""),
        "skill": first.get("skill", ""),
        "done": False,
    }
