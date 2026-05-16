# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

面试 AI 辅导工具（Interview Copilot）——基于 LLM 的交互式 CLI 面试练习、简历点评、投递记录管理平台。

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量（复制模板并填入真实密钥）
cp .env.example .env

# 运行
python main.py

# 向量模型连通性测试
python tests/test_embedding.py
```

注意：`.env.example` 已包含所有必要变量，`cp .env.example .env` 后填入真实密钥即可。

## 技术栈

| 组件 | 技术 |
|------|------|
| LLM | DeepSeek（OpenAI 兼容接口），通过 `langchain-openai` 调用 |
| 向量模型 | 阿里云百炼 `text-embedding-v4`（OpenAI 兼容接口） |
| 向量库 | ChromaDB |
| 数据库 | MySQL（SQLAlchemy ORM + pymysql），仅面试记录使用 |
| PDF 解析 | pdfplumber |
| 配置管理 | python-dotenv（`.env`） |

## 架构

```
main.py（CLI 菜单，交互式 input() 驱动，无 CLI 参数）
├── src/core/          — LLM 工厂、提示词模板、对话历史
├── src/interview/     — 面试引擎（出题、评分、报告）
├── src/resume/        — PDF 解析 + LLM 简历诊断
├── src/rag/           — ChromaDB 向量存储与检索
├── src/db/            — SQLAlchemy 引擎、ORM 模型
├── src/delivery/      — 投递记录 CRUD
├── src/io/            — 题目导入导出
└── src/user/          — 用户 ID 管理、技能清单 + 简历持久化
```

### 核心数据流

- **LLM 调用**：所有 LLM 请求通过 `src/core/llm_client.py:get_llm()` 创建 LangChain ChatOpenAI 实例（连接 DeepSeek）
- **向量检索**：`src/rag/knowledge_base.py:retrieve(query, k)` 检索题库；底层用百炼 embedding + ChromaDB
- **数据持久化**：
  - 题库存储在 `data/questions.json`（60 道题）
  - 用户数据在 `data/users/{user_id}/`（config.json、resume.txt、skills.json、delivery.json、reports/）
  - 面试记录存 MySQL，投递记录存 `data/users/{user_id}/delivery.json`
  - 无数据库迁移工具，`init_db()` 用 `create_all()` 直接建表
- **题库导入**：`src/io/importer.py` 支持 JSON/CSV/TXT，按 question 文本去重，导入后重建 ChromaDB 索引

### 数据库表

```
interview_sessions: id, user_id, session_type, started_at, finished_at, total_score, report
interview_records:  id, session_id(FK), question, answer, score, feedback, sort_order
```

投递记录存储在 `data/users/{user_id}/delivery.json`（JSON 数组，非数据库），status 允许值：`未投递`、`已投递`、`测评`、`笔试`、`一面`、`二面`、`三面`、`终面`、`offer`、`已终止`。

## CLI 菜单功能

| 选项 | 功能 | 入口函数 |
|------|------|----------|
| 1 | 面试模拟（随机出题→用户作答→LLM 评分→综合报告） | `main.py:run_interview()` |
| 2 | 简历管理（子菜单：上传/点评/岗位匹配） | `main.py:_resume_management()` |
| 4 | 题目导入（JSON/CSV/TXT→去重→重建向量索引） | `main.py:_import_questions()` |
| 5 | 简历场景出题（加载技能→RAG 检索→LLM 生成场景题→可选练习） | `main.py:_resume_question()` |
| 6 | 投递记录管理（CRUD + 统计 + JSON 导入） | `main.py:_delivery_management()` |

**简历管理子菜单**：

| 子选项 | 功能 | 入口函数 |
|--------|------|----------|
| 1 | 上传简历（PDF 解析→持久化到用户目录） | `main.py:_upload_resume()` |
| 2 | 简历点评（加载已保存简历→6 维度诊断→技能提取→可选导出） | `main.py:_resume_review()` |
| 3 | 岗位匹配分析（加载已保存简历 + JD→匹配度+等级+建议→可选导出） | `main.py:_jd_match()` |

投递状态流转：`未投递` → `已投递` → `测评` → `笔试` → `一面` → `二面` → `三面` → `终面` → `offer` / `已终止`

## 已知问题

- `rich` 在 `requirements.txt` 中声明但代码中未使用
- 无测试框架（pytest/unittest），仅有一个独立连通性测试脚本
- 无 linting/formatting 配置
