# Interview Copilot

面试 AI 辅导工具 — 基于 LLM 的 Web 面试练习、简历点评、投递记录管理平台。

## 功能

- **面试模拟**：从题库抽取题目，用户作答后由 LLM 流式评分并生成综合报告
- **简历管理**：上传 PDF 简历，LLM 流式进行六维度诊断分析并提取技能清单
- **岗位匹配**：输入 JD，LLM 流式分析简历与岗位的匹配度、等级及针对性建议
- **场景出题**：基于简历技能通过 RAG 检索题库，LLM 生成真实业务场景面试题
- **题目导入**：支持 JSON/CSV/TXT 批量导入面试题，自动去重并重建向量索引
- **投递记录**：管理求职投递进度，支持增删改查、状态筛选和统计概览

## 环境准备

### 1. Python（后端）

确保已安装 **Python 3.10+**：

```bash
python --version
# Python 3.10.x 或更高版本
```

如果未安装，前往 [python.org](https://www.python.org/downloads/) 下载安装，安装时勾选 **Add Python to PATH**。

### 2. Node.js（前端）

确保已安装 **Node.js 18+**：

```bash
node --version
# v18.x.x 或更高版本
```

如果未安装，前往 [nodejs.org](https://nodejs.org/) 下载 LTS 版本。

### 3. API Key

需要准备以下 API Key：
- **DeepSeek API Key**：用于 LLM 调用，前往 [platform.deepseek.com](https://platform.deepseek.com/) 获取
- **阿里云百炼 API Key**：用于向量模型，前往 [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com/) 获取

## 快速开始

### 后端

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 API Key（见下方配置说明）

# 3. 启动后端服务
python main.py
# 启动后访问 http://localhost:8000/docs 查看 API 文档
```

### 前端

```bash
# 新开一个终端
cd frontend

# 1. 安装依赖
npm install

# 2. 启动开发服务器
npm run dev
```

浏览器打开 http://localhost:5173 即可使用。

### CLI 模式

如果不使用 Web 界面，也可以通过命令行交互：

```bash
python main.py --cli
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

# MySQL（可选，仅面试记录持久化需要）
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=interview_coach
```

## 技术栈

| 组件 | 技术 |
|------|------|
| LLM | DeepSeek（OpenAI 兼容接口） |
| 向量模型 | 阿里云百炼 text-embedding-v4 |
| 向量库 | ChromaDB |
| PDF 解析 | pdfplumber |
| 后端 | FastAPI + uvicorn |
| 前端 | Vue 3 + Vite + Element Plus |
| 数据存储 | JSON 文件 + MySQL（可选） |
