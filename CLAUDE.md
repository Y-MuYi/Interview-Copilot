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
| 数据存储 | JSON 文件 |
| PDF 解析 | pdfplumber |
| 配置管理 | python-dotenv（`.env`） |
| Web 后端 | FastAPI + uvicorn |
| Web 前端 | Vue 3 + Vite + Element Plus + Pinia |

## 架构

```
main.py                          # 入口：--cli 走 CLI 交互，否则启动 FastAPI
├── src/                         # 业务逻辑层（前后端共用）
│   ├── core/                    # LLM 工厂、提示词模板、对话历史
│   │   ├── llm_client.py       # get_llm() → ChatOpenAI（DeepSeek）
│   │   ├── prompts.py          # 评分 / JD 匹配 / 报告模板
│   │   └── history.py          # QAPair / ConversationHistory 数据类
│   ├── interview/               # 面试引擎
│   │   └── engine.py           # 无放回抽题、LLM 评分（流式）、报告生成（流式）
│   ├── resume/                  # 简历处理
│   │   └── analyzer.py         # PDF 解析、简历诊断（流式）、技能提取、JD 匹配（流式）
│   ├── rag/                     # 向量检索
│   │   └── knowledge_base.py   # 百炼 embedding + ChromaDB 构建与查询
│   ├── delivery/                # 投递记录 CRUD
│   │   └── manager.py          # JSON 文件读写、增删改查、统计、批量导入
│   ├── io/                      # 题目导入导出
│   │   ├── importer.py         # JSON/CSV/TXT 解析 → 去重 → 重建向量索引
│   │   └── exporter.py         # 导出 Markdown 报告
│   ├── user/                    # 用户管理与数据持久化
│   │   └── manager.py          # 用户目录、多份简历存储、面试记录存储
│   ├── db/                      # 常量
│   │   └── models.py           # DELIVERY_STATUSES、STATUS_NORMALIZE
│   └── cli/                     # 空包（CLI 逻辑在 main.py 中）
├── api/                         # FastAPI 路由层
│   ├── app.py                   # FastAPI 实例 + CORS + 路由挂载
│   ├── users.py                 # GET/POST /api/users
│   ├── resumes.py               # 简历上传 / 诊断(流式) / 报告下载 / JD 匹配(流式)
│   ├── interviews.py            # 面试开始 / 作答(流式评分) / 场景出题
│   ├── questions.py             # 题库列表 / 导入
│   └── delivery.py              # 投递记录 CRUD + 统计 + 批量导入
├── frontend/                    # Vue 3 前端
│   └── src/
│       ├── views/               # Dashboard / Resume / Interview / Questions / Delivery
│       ├── components/          # 公共组件
│       ├── router/              # Vue Router（5 个路由）
│       ├── stores/              # Pinia（当前用户状态）
│       └── api/                 # axios 请求封装
├── data/                        # 数据目录
│   └── questions.json           # 题库
├── chroma_db/                   # ChromaDB 向量持久化
└── tests/
    └── test_embedding.py        # 向量模型连通性测试
```

### 核心数据流

- **LLM 调用**：`src/core/llm_client.py:get_llm()` → LangChain ChatOpenAI（DeepSeek）
- **向量检索**：`src/rag/knowledge_base.py:retrieve(query, k)` → 百炼 embedding + ChromaDB
- **流式传输**：简历诊断、JD 匹配、面试评分、报告生成均使用 SSE（Server-Sent Events）

### 数据持久化（全部 JSON 文件）

```
data/
├── questions.json                                       # 题库
└── users/{user_id}/
    ├── config.json                                      # 用户信息
    ├── delivery.json                                    # 投递记录
    ├── resumes/{resume_id}/
    │   ├── meta.json                                    # 简历元信息
    │   ├── resume.txt                                   # 简历原文
    │   ├── skills.json                                  # 技能清单
    │   └── analyze_report.md                            # 诊断报告
    └── interviews/{session_id}/
        ├── meta.json                                    # 会话元信息 + 总分
        ├── questions.json                               # 抽取的题目
        ├── records.json                                 # 作答记录 + 评分 + 反馈
        └── report.md                                    # 综合报告
```

### 投递状态流转

`未投递` → `已投递` → `测评` → `笔试` → `一面` → `二面` → `三面` → `终面` → `offer` / `已终止`

## API 接口

启动后访问 `http://localhost:8000/docs` 查看 Swagger 文档。

| 路由前缀 | 功能 |
|----------|------|
| `/api/users` | 用户列表、创建 |
| `/api/resumes` | 简历上传、诊断（SSE）、报告下载、JD 匹配（SSE） |
| `/api/interviews` | 面试开始、作答（SSE 流式评分）、综合报告、场景出题 |
| `/api/questions` | 题库列表、文件导入 |
| `/api/delivery` | 投递记录 CRUD、统计、JSON 批量导入 |
| `/api/health` | 健康检查 |

## 已知问题

- `rich` 在 `requirements.txt` 中声明但代码中未使用
- `src/cli/` 目录为空包，CLI 逻辑直接写在 `main.py` 中
- 面试会话存储在内存中（`api/interviews.py` 的 `_sessions`），重启丢失；已完成的会话会持久化到 JSON
- 无测试框架（pytest/unittest），仅有一个独立连通性测试脚本
- 无 linting/formatting 配置
