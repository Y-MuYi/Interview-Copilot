"""对话历史管理。"""

from dataclasses import dataclass, field
from datetime import datetime



@dataclass
class QAPair:
    """一对问答记录。"""
    question: str
    answer: str = ""
    score: float | None = None
    feedback: str = ""


@dataclass
class ConversationHistory:
    """面试对话历史。"""
    records: list[QAPair] = field(default_factory=list)

    def add_question(self, question: str) -> None:
        self.records.append(QAPair(question=question))

    def set_answer(self, answer: str) -> None:
        if self.records:
            self.records[-1].answer = answer

    def set_score(self, score: float, feedback: str) -> None:
        if self.records:
            self.records[-1].score = score
            self.records[-1].feedback = feedback

    @property
    def total_score(self) -> float:
        scored = [r for r in self.records if r.score is not None]
        if not scored:
            return 0.0
        return sum(r.score for r in scored) / len(scored) * 10

    def to_text(self) -> str:
        lines = []
        for i, r in enumerate(self.records, 1):
            lines.append(f"第{i}题：{r.question}")
            lines.append(f"回答：{r.answer}")
            if r.score is not None:
                lines.append(f"得分：{r.score}/10  反馈：{r.feedback}")
            lines.append("")
        return "\n".join(lines)

    def save_to_db(self, user_id: str, session_type: str = "interview") -> int:
        """将本次会话历史保存到 MySQL，返回 session ID。"""
        from src.db.engine import init_db, get_session
        from src.db.models import InterviewSession, InterviewRecord

        scored = [r for r in self.records if r.score is not None]
        total = sum(r.score for r in scored) / len(scored) if scored else None

        now = datetime.now()
        init_db()
        db = get_session()
        try:
            session = InterviewSession(
                user_id=user_id,
                session_type=session_type,
                started_at=now,
                finished_at=now,
                total_score=total,
            )
            db.add(session)
            db.flush()

            for i, r in enumerate(self.records):
                record = InterviewRecord(
                    session_id=session.id,
                    question=r.question,
                    answer=r.answer,
                    score=r.score,
                    feedback=r.feedback,
                    sort_order=i,
                )
                db.add(record)

            db.commit()
            return session.id
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
