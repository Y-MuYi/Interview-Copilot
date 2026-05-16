"""LLM 通用交互接口，支持切换不同模型。"""

from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

load_dotenv()


def get_llm(temperature: float = 0.7) -> ChatOpenAI:
    """返回配置好的 LLM 实例。

    通过环境变量 OPENAI_API_KEY / OPENAI_BASE_URL / OPENAI_MODEL 控制，
    可无缝切换 OpenAI、DeepSeek、本地 Qwen 等兼容 OpenAI 的服务。
    """
    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        base_url=os.getenv("OPENAI_BASE_URL"),
        temperature=temperature,
    )
