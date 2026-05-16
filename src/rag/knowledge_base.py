"""RAG 知识库：面试题的向量存储与检索。"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

load_dotenv()

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CHROMA_DIR = Path(__file__).resolve().parents[2] / "chroma_db"


class _Embeddings(Embeddings):
    """直接用 OpenAI client 调用 DashScope 兼容接口，不做 tokenization。"""

    def __init__(self, model: str, base_url: str, api_key: str):
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for i in range(0, len(texts), 10):
            batch = texts[i : i + 10]
            resp = self.client.embeddings.create(model=self.model, input=batch)
            vectors.extend(d.embedding for d in resp.data)
        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


def _get_embeddings() -> _Embeddings:
    return _Embeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-v4"),
        base_url=os.getenv("EMBEDDING_BASE_URL"),
        api_key=os.getenv("EMBEDDING_API_KEY"),
    )


def load_questions(path: Path | None = None) -> list[dict]:
    """从 JSON 文件加载面试题。"""
    path = path or DATA_DIR / "questions.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def build_vectorstore(questions: list[dict] | None = None) -> Chroma:
    """从面试题列表构建向量数据库。"""
    questions = questions or load_questions()
    docs = [
        Document(
            page_content=q["question"],
            metadata={
                "answer_points": q.get("answer_points", ""),
                "tags": q.get("tags", ""),
                "difficulty": q.get("difficulty", "medium"),
                "source": q.get("source", ""),
            },
        )
        for q in questions
    ]
    embeddings = _get_embeddings()
    return Chroma.from_documents(docs, embeddings, persist_directory=str(CHROMA_DIR))


def get_vectorstore() -> Chroma:
    """获取已有的向量数据库，不存在则自动构建。"""
    embeddings = _get_embeddings()
    if CHROMA_DIR.exists() and any(CHROMA_DIR.iterdir()):
        return Chroma(persist_directory=str(CHROMA_DIR), embedding_function=embeddings)
    return build_vectorstore()


def retrieve(query: str, k: int = 3) -> list[Document]:
    """根据查询召回 Top-K 最相关的面试题。"""
    store = get_vectorstore()
    return store.similarity_search(query, k=k)
