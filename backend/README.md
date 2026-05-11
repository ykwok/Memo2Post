# Transcript Maximizer API

录音文字收益最大化系统后端。

## 技术栈

- Python 3.11 + FastAPI
- PostgreSQL + pgvector
- SQLAlchemy + Alembic
- LangChain + OpenAI
- pytest

## 快速开始

### 本地开发

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 设置环境变量
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/transcript_maximizer"
export OPENAI_API_KEY="sk-..."

# 3. 启动服务
uvicorn app.main:app --reload
```

### Docker Compose

```bash
export OPENAI_API_KEY="sk-..."
docker-compose up --build
```

## 数据库迁移

```bash
alembic upgrade head
```

## 运行测试

```bash
pytest
```

## API 文档

启动后访问: http://localhost:8000/docs

## 核心模块

- **录音稿管理** (`/api/v1/transcripts`): 上传、列表、详情、删除
- **AI Pipeline** (`/api/v1/pipeline`): 社交媒体生成、Skill提取、课程生成
- **内容管理** (`/api/v1/content`): 社交媒体内容、Skill库、课程列表与详情
