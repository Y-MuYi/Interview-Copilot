# Interview Copilot

面试 AI 辅导工具 — 基于 LLM 的交互式 CLI 面试练习平台。

## 功能

- **面试模拟**：从题库抽取题目，用户作答后由 LLM 评分并生成综合报告
- **简历管理**：上传 PDF 简历，LLM 进行六维度诊断分析并提取技能清单
- **岗位匹配**：输入 JD，LLM 分析简历与岗位的匹配度、等级及针对性建议
- **场景出题**：基于简历技能通过 RAG 检索题库，LLM 生成真实业务场景面试题
- **题目导入**：支持 JSON/CSV/TXT 批量导入面试题，自动去重并重建向量索引
- **投递记录**：管理求职投递进度，支持增删改查、状态筛选和统计概览

## 快速开始

```bash
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入 API Key
python main.py
```

## 配置

`.env` 文件需要以下变量：

```bash
# LLM（DeepSeek）
OPENAI_API_KEY=sk-xxx
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-v4-flash

# 向量模型（阿里云百炼）
EMBEDDING_MODEL=text-embedding-v4
EMBEDDING_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
EMBEDDING_API_KEY=sk-xxx
```

## 技术栈

LLM: DeepSeek | 向量模型: 阿里云百炼 text-embedding-v4 | 向量库: ChromaDB | PDF 解析: pdfplumber
