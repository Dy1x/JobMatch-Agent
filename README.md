# JobMatch Agent

基于 LangChain + FastAPI 的简历-JD 智能匹配与多岗位推荐 Agent 系统。

项目面向求职简历优化与岗位投递决策场景，支持 JD 结构化抽取、简历解析、匹配评分、差距分析、简历改写、防幻觉校验、多岗位排序和 Markdown 报告生成。

## 功能概览

- JD 结构化抽取：从岗位描述中提取岗位名称、技能要求、经验要求、职责和关键词。
- 简历结构化解析：支持文本简历和 PDF / TXT / Markdown 文件解析。
- 匹配评分：分析简历与岗位之间的技能、经验、项目和关键词匹配情况。
- 差距分析：输出技能缺口、项目描述问题、关键词缺失和面试风险。
- 简历改写：根据岗位要求生成更贴合 JD 的简历优化建议。
- 防幻觉校验：检查改写内容中是否存在虚构技能、无依据指标、夸大职责等风险。
- 多岗位匹配排序：支持同一份简历对多个 JD 进行批量匹配和投递优先级排序。
- Web 工作台：提供可视化页面展示匹配、差距、改写、报告、历史记录和 Tool Trace。
- MySQL 历史记录：保存每次分析结果，支持历史查询。

## 技术栈

- Python
- LangChain
- FastAPI
- Pydantic
- DeepSeek API / OpenAI-compatible API
- MySQL
- PyMuPDF / PDF parsing
- HTML / CSS / JavaScript

## 项目结构

```text
JobMatch-Agent
|-- app.py                  # FastAPI entry point
|-- agent/                  # JobMatchAgent workflow orchestration
|-- chains/                 # LangChain chains
|-- config/                 # prompts and settings
|-- frontend/               # web UI
|-- loaders/                # resume and JD loaders
|-- memory/                 # local history helpers
|-- reports/                # report templates and samples
|-- schemas/                # Pydantic output schemas
|-- services/               # business services
|-- storage/                # MySQL storage layer
`-- tools/                  # LangChain tools
```

## 快速启动

1. 创建虚拟环境

```bash
python -m venv .venv
```

2. 激活虚拟环境

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

3. 安装依赖

```bash
pip install -r requirements.txt
```

4. 配置环境变量

复制 `.env.example` 为 `.env`，并填写自己的 API Key 与 MySQL 配置。

```env
DEEPSEEK_API_KEY=your_api_key_here
MODEL_NAME=deepseek-chat
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=jobmatch_agent
MYSQL_CHARSET=utf8mb4
```

5. 创建 MySQL 数据库

```sql
CREATE DATABASE jobmatch_agent DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

6. 启动服务

```bash
python app.py
```

访问：

```text
http://127.0.0.1:8000/
```

## API

- `GET /api/health`：服务健康检查
- `POST /api/analyze`：单岗位文本分析
- `POST /api/analyze-file`：上传简历文件并分析
- `POST /api/analyze-multiple`：多岗位批量匹配
- `GET /api/history`：查询历史记录列表
- `GET /api/history/{analysis_id}`：查询单条历史分析详情
