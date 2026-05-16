"""简历解析与点评。"""

from pathlib import Path

import pdfplumber
from src.core.llm_client import get_llm
from src.core.prompts import JD_MATCH_TEMPLATE


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """从 PDF 文件提取文本。"""
    text_parts = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
    return "\n".join(text_parts)


def analyze_resume(resume_text: str) -> str:
    """分析简历并返回诊断报告。"""
    llm = get_llm(temperature=0.3)
    prompt = f"""请对以下简历进行诊断分析，输出结构化的点评报告。

简历内容：
{resume_text}

请输出：
1. 核心技能提取（列表）
2. 项目经历亮点
3. 优势分析
4. 不足与改进建议
5. 岗位匹配度评估
6. 排版与格式建议（是否适合一页纸）
"""
    response = llm.invoke(prompt)
    return response.content.strip()


def extract_skills(resume_text: str) -> list[str]:
    """从简历中提取技能列表。"""
    llm = get_llm(temperature=0.2)
    prompt = f"""从以下简历中提取所有技术技能，只输出 JSON 数组格式。

简历：
{resume_text}
"""
    response = llm.invoke(prompt)
    import json
    try:
        return json.loads(response.content.strip())
    except json.JSONDecodeError:
        return []


def stream_analyze_resume(resume_text: str):
    """流式分析简历，逐 token yield 文本块。"""
    llm = get_llm(temperature=0.3)
    prompt = f"""请对以下简历进行诊断分析，输出结构化的点评报告。

简历内容：
{resume_text}

请输出：
1. 核心技能提取（列表）
2. 项目经历亮点
3. 优势分析
4. 不足与改进建议
5. 岗位匹配度评估
6. 排版与格式建议（是否适合一页纸）
"""
    for chunk in llm.stream(prompt):
        if chunk.content:
            yield chunk.content


def stream_analyze_jd_match(resume_text: str, jd_text: str):
    """流式分析 JD 匹配度，逐 token yield 文本块。"""
    llm = get_llm(temperature=0.3)
    prompt = JD_MATCH_TEMPLATE.format(resume_text=resume_text, jd_text=jd_text)
    for chunk in llm.stream(prompt):
        if chunk.content:
            yield chunk.content


def analyze_jd_match(resume_text: str, jd_text: str) -> str:
    """分析简历与 JD 的匹配度，返回匹配报告。"""
    llm = get_llm(temperature=0.3)
    prompt = JD_MATCH_TEMPLATE.format(resume_text=resume_text, jd_text=jd_text)
    response = llm.invoke(prompt)
    return response.content.strip()
