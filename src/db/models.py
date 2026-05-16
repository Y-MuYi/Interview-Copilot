"""数据库 ORM 模型。"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class InterviewSession(Base):
    """面试会话。"""

    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(100), nullable=False, index=True)
    session_type = Column(String(50), nullable=False)  # interview / resume_scenario
    started_at = Column(DateTime, default=datetime.now)
    finished_at = Column(DateTime, nullable=True)
    total_score = Column(Float, nullable=True)
    report = Column(Text, nullable=True)

    records = relationship("InterviewRecord", back_populates="session", order_by="InterviewRecord.sort_order")


class InterviewRecord(Base):
    """作答记录。"""

    __tablename__ = "interview_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    score = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)
    sort_order = Column(Integer, nullable=False)

    session = relationship("InterviewSession", back_populates="records")


# --- 状态流转顺序 ---
DELIVERY_STATUSES = [
    "未投递", "已投递", "测评", "笔试",
    "一面", "二面", "三面", "终面", "offer", "已终止",
]

# 旧状态 → 新状态 映射
STATUS_NORMALIZE = {
    "笔试进行中": "笔试",
    "测评中": "测评",
    "面试安排中": "一面",
    "初试通过": "二面",
    "复试通过": "三面",
    "offer 待议": "offer",
    "已发 offer": "offer",
    "已接受": "offer",
    "已拒绝": "已终止",
    "流程终止": "已终止",
}


def normalize_status(status: str) -> str:
    """将旧状态值映射到标准状态值。"""
    return STATUS_NORMALIZE.get(status, status)


class DeliveryRecord(Base):
    """投递记录。"""

    __tablename__ = "delivery_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String(200), nullable=False)
    status = Column(String(50), nullable=False, default="未投递")
    job_url = Column(String(500), nullable=True)
    apply_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)
