"""测试阿里云百炼向量模型连通性。"""

import sys
from pathlib import Path

from dotenv import load_dotenv
import os

load_dotenv()

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openai import OpenAI


def test_embedding():
    model = os.getenv("EMBEDDING_MODEL", "text-embedding-v4")
    base_url = os.getenv("EMBEDDING_BASE_URL")
    api_key = os.getenv("EMBEDDING_API_KEY")

    print(f"模型: {model}")
    print(f"地址: {base_url}")
    print(f"Key:  {api_key[:8]}...{api_key[-4:]}" if api_key and len(api_key) > 12 else f"Key: {api_key}")
    print()

    client = OpenAI(api_key=api_key, base_url=base_url)

    texts = ["HashMap 的底层实现原理是什么？", "TCP 三次握手的过程是什么？"]

    print("正在调用 embedding 接口...")
    resp = client.embeddings.create(model=model, input=texts)

    vectors = [item.embedding for item in resp.data]
    print(f"返回 {len(vectors)} 个向量")
    print(f"向量维度: {len(vectors[0])}")
    print(f"前5维: {vectors[0][:5]}")
    print("\n测试通过！")


if __name__ == "__main__":
    test_embedding()
