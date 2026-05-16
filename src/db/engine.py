"""数据库引擎与会话工厂。"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.db.models import Base

load_dotenv()


def _get_engine():
    host = os.getenv("MYSQL_HOST", "localhost")
    port = os.getenv("MYSQL_PORT", "3306")
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "interview_coach")
    url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}?charset=utf8mb4"
    return create_engine(url, echo=False)


engine = _get_engine()
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """建表（已存在则跳过）。"""
    Base.metadata.create_all(engine)


def get_session():
    """获取数据库会话（需手动 close）。"""
    return SessionLocal()
