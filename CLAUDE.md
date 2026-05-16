# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

面试 AI 辅导工具（Interview Copilot）——基于 LLM 的 Web + CLI 面试练习、简历点评、投递记录管理平台。

## 快速开始

```bash
# 后端
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入 API Key
python main.py                          # 默认启动 Web 服务 http://localhost:8000
python main.py --cli                    # CLI 模式

# 前端
cd frontend
npm install
npm run dev                             # http://localhost:5173

# 向量模型连通性测试
python tests/test_embedding.py
```

## 技术栈

| 组件 | 技术 |
|------|------|
| LLM | DeepSeek（OpenAI 兼容接口），通过 `langchain-openai` 调用 |
| 向量模型 | 阿里云百炼 `text-embedding-v4`（OpenAI 兼容接口） |
| 向量库 | ChromaDB |
| 数据库 | MySQL（SQLAlchemy ORM + pymysql），仅面试记录使用 |
| PDF 解析 | pdfplumber |
| 配置管理 | python-dotenv（`.env`） |
| Web 后端 | FastAPI + uvicorn |
| Web 前端 | Vue 3 + Vite + Element Plus |

## 架构

```
main.py（入口，--cli 走 CLI，否则启动 FastAPI）
├── src/               — 业务逻辑层（前后端共用）
│   ├── core/          — LLM 工厂、提示词模板、对话历史
│   ├── interview/     — 面试引擎（出题、评分、报告）
│   ├── resume/        — PDF 解析 + LLM 简历诊断
│   ├── rag/           — ChromaDB 向量存储与检索
│   ├── db/            — SQLAlchemy 引擎、ORM 模型
│   ├── delivery/      — 投递记录 CRUD（JSON 文件存储）
│   ├── io/            — 题目导入导出
│   └── user/          — 用户 ID 管理、技能清单 + 简历持久化
├── api/               — FastAPI 路由层
│   ├── app.py         — FastAPI 实例 + CORS + 路由挂载
│   ├── users.py       — /api/users
│   ├── resumes.py     — /api/resumes
│   ├── interviews.py  — /api/interviews
│   ├── questions.py   — /api/questions
│   └── delivery.py    — /api/delivery
└── frontend/          — Vue 3 前端
    └── src/
        ├── views/     — 页面（Dashboard/Resume/Interview/Questions/Delivery）
        ├── router/    — Vue Router
        ├── stores/    — Pinia 状态管理
        └── api/       — axios 请求封装
```

### 核心数据流

- **LLM 调用**：`src/core/llm_client.py:get_llm()` → LangChain ChatOpenAI（DeepSeek）
- **向量检索**：`src/rag/knowledge_base.py:retrieve(query, k)` → 百炼 embedding + ChromaDB
- **数据持久化**：
  - 题库：`data/questions.json`
  - 用户数据：`data/users/{user_id}/`（config.json、resumes/{resume_id}/、delivery.json、reports/）
  - 每份简历独立目录：`resumes/{resume_id}/`（meta.json、resume.txt、skills.json、analyze_report.txt）
  - 面试记录：MySQL（需手动 `create_all()` 建表）
- **题库导入**：`src/io/importer.py` → JSON/CSV/TXT → 去重 → 重建 ChromaDB 索引

### 投递状态流转

`未投递` → `已投递` → `测评` → `笔试` → `一面` → `二面` → `三面` → `终面` → `offer` / `已终止`

## API 接口

启动后访问 `http://localhost:8000/docs` 查看 Swagger 文档。

## 已知问题

- `rich` 在 `requirements.txt` 中声明但代码中未使用
- 无测试框架（pytest/unittest），仅有一个独立连通性测试脚本
- 无 linting/formatting 配置
