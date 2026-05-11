# 开发者指南

> 面向开发者的本地环境搭建、项目结构说明和贡献指南。

---

## 目录

1. [环境要求](#环境要求)
2. [本地开发环境搭建](#本地开发环境搭建)
3. [项目结构详解](#项目结构详解)
4. [Docker 启动方式](#docker-启动方式)
5. [数据库迁移](#数据库迁移)
6. [运行测试](#运行测试)
7. [API 开发规范](#api-开发规范)
8. [贡献指南](#贡献指南)

---

## 环境要求

| 依赖 | 版本 | 说明 |
|------|------|------|
| Python | 3.11+ | 后端运行环境 |
| Node.js | 20+ | 前端运行环境 |
| PostgreSQL | 15+ | 主数据库，需启用 pgvector 扩展 |
| Docker | 24.0+ | 容器化部署 |
| Docker Compose | v2.20+ | 多服务编排 |
| OpenAI API Key | — | AI Pipeline 必需 |

---

## 本地开发环境搭建

### 方式一：Docker Compose（推荐）

适合快速启动完整环境，无需手动安装数据库。

```bash
# 1. 克隆仓库
git clone https://github.com/ykwok/Memo2Post.git
cd Memo2Post

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env，填入 OPENAI_API_KEY 和数据库密码

# 3. 使用开发模式启动（支持热重载）
docker-compose -f docker-compose.yml -f docker-compose.override.yml up --build
```

开发模式特性：
- 后端代码变更自动重载（uvicorn `--reload`）
- 前端 Vite 开发服务器支持 HMR
- PostgreSQL 和 Qdrant 自动启动

访问地址：
- 前端：http://localhost:3000
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

### 方式二：手动启动（前后端分离开发）

适合需要调试单端代码的场景。

#### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（或创建 .env 文件）
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/transcript_maximizer"
export OPENAI_API_KEY="sk-your-key"

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端

```bash
cd frontend

# 安装依赖
npm install

# 配置 API 基地址（如后端不是 localhost:8000）
export VITE_API_BASE_URL="http://localhost:8000"

# 启动开发服务器
npm run dev
```

前端开发服务器默认运行在 http://localhost:5173。

---

## 项目结构详解

### 后端（`backend/`）

```
backend/
├── app/
│   ├── main.py              # FastAPI 应用入口
│   │                          - 注册路由、配置 CORS、生命周期管理
│   ├── config.py            # Pydantic Settings 配置管理
│   │                          - 支持 .env 文件和环境变量覆盖
│   ├── database.py          # SQLAlchemy 引擎、Session、Base
│   │                          - 自动启用 pgvector 扩展
│   ├── models.py            # 5 个 ORM 实体
│   │                          - RecordingTranscript, ContentFragment
│   │                          - SocialMediaContent, CourseModule/CourseLesson
│   │                          - SkillEntry
│   ├── schemas.py           # Pydantic 请求/响应模型
│   ├── dependencies.py      # FastAPI 依赖（如数据库 Session）
│   ├── routers/
│   │   ├── transcripts.py   # 录音稿 CRUD + 文件上传（5 个端点）
│   │   ├── content.py       # 内容查询：社媒 / Skill / 课程（4 个端点）
│   │   └── pipelines.py     # AI Pipeline 触发（3 个端点）
│   └── services/
│       ├── text_preprocessing.py    # 文本清洗、滑动窗口分块
│       ├── llm_client.py            # OpenAI Chat + Embedding 封装
│       │                              - 自动重试（指数退避）
│       │                              - JSON 模式响应解析
│       ├── vector_store.py          # pgvector 向量存储与相似度搜索
│       ├── pipeline_social_media.py # 社媒生成 Pipeline（2 阶段 LLM）
│       ├── pipeline_skills.py       # Skill 提取 Pipeline（向量化去重）
│       └── pipeline_course.py       # 课程生成 Pipeline（K-Means + LLM）
├── alembic/                 # 数据库迁移脚本
│   └── versions/
│       └── 001_initial.py   # 初始迁移（创建全部表和索引）
├── tests/                   # pytest 测试套件
│   ├── conftest.py          # 测试配置（SQLite 内存数据库）
│   ├── test_transcripts.py  # 录音稿接口测试
│   ├── test_content.py      # 内容查询接口测试
│   └── test_pipelines.py    # Pipeline 接口测试
├── scripts/
│   └── entrypoint.sh        # 容器启动入口（等待 DB + 执行迁移）
├── Dockerfile               # 多阶段构建（builder + runtime）
└── requirements.txt
```

### 前端（`frontend/`）

```
frontend/
├── src/
│   ├── main.tsx             # React 应用入口
│   ├── App.tsx              # 路由配置（7 个页面）
│   ├── index.css            # Tailwind CSS 导入 + 全局样式
│   ├── lib/
│   │   ├── api.ts           # Axios 客户端封装
│   │   │                      - 统一错误处理
│   │   │                      - FormData 自动去 Content-Type
│   │   ├── types.ts         # TypeScript 类型定义
│   │   └── utils.ts         # 工具函数（cn, formatDate）
│   ├── components/
│   │   └── Layout.tsx       # 侧边栏导航布局
│   └── pages/
│       ├── Upload.tsx           # 文件上传（拖拽 + 点击）
│       ├── Transcripts.tsx      # 录音稿列表（分页 + 筛选 + 搜索）
│       ├── TranscriptDetail.tsx # 详情页 + 3 个 Pipeline 触发按钮
│       ├── SocialMedia.tsx      # 社媒草稿管理（编辑弹窗 + 复制）
│       ├── Skills.tsx           # Skill 库（视角筛选 + 语义搜索）
│       └── Courses.tsx          # 课程体系（生成弹窗 + 课时详情）
├── public/
│   └── icons.svg            # 图标资源
├── Dockerfile               # 多阶段构建（Node 构建 + nginx 服务）
├── nginx.conf               # nginx 生产配置
└── package.json
```

---

## Docker 启动方式

### 生产模式

```bash
docker-compose up --build -d
```

- 使用多阶段构建优化镜像体积
- 后端镜像 < 200 MB，前端镜像 < 50 MB
- 所有服务配置健康检查

### 开发模式

```bash
docker-compose -f docker-compose.yml -f docker-compose.override.yml up --build
```

开发模式覆盖配置（`docker-compose.override.yml`）提供：
- 后端源码挂载 + uvicorn `--reload`
- 前端源码挂载 + Vite HMR
- 端口映射保持与生产一致

### 服务依赖关系

```
frontend (3000) → backend (8000) → postgres (5432)
                              → qdrant (6333)
```

### 常用命令

```bash
# 查看日志
docker-compose logs -f backend
docker-compose logs -f frontend

# 进入容器调试
docker-compose exec backend bash
docker-compose exec postgres psql -U appuser -d audioprofit

# 重启单个服务
docker-compose restart backend

# 完全清理
docker-compose down -v
```

---

## 数据库迁移

项目使用 Alembic 管理数据库 schema 变更。

### 自动迁移

容器首次启动时，`entrypoint.sh` 会自动执行：

```bash
alembic upgrade head
```

### 手动执行迁移

```bash
cd backend

# 升级至最新版本
alembic upgrade head

# 降级一个版本
alembic downgrade -1

# 查看当前版本
alembic current

# 查看历史
alembic history
```

### 创建新迁移

修改 `models.py` 后：

```bash
cd backend
alembic revision --autogenerate -m "描述变更内容"
# 检查生成的迁移脚本，确认无误后执行
alembic upgrade head
```

---

## 运行测试

### 后端测试

```bash
cd backend

# 运行全部测试
pytest

# 运行指定模块
pytest tests/test_transcripts.py
pytest tests/test_content.py
pytest tests/test_pipelines.py

# 显示详细输出
pytest -v

# 带覆盖率报告
pytest --cov=app --cov-report=term-missing
```

测试使用 SQLite 内存数据库（通过 `conftest.py` 配置），无需启动 PostgreSQL。

### 前端测试

当前前端暂未配置测试框架，推荐后续引入 Vitest + React Testing Library。

---

## API 开发规范

### 路由注册

```python
# app/main.py
app.include_router(transcripts.router, prefix=f"{settings.API_V1_PREFIX}/transcripts")
app.include_router(pipelines.router, prefix=f"{settings.API_V1_PREFIX}/pipeline")
app.include_router(content.router, prefix=settings.API_V1_PREFIX)
```

### 响应包装

所有端点返回 `StandardResponse`：

```python
from app.schemas import StandardResponse

@router.get("", response_model=StandardResponse)
async def list_items(...):
    return StandardResponse(success=True, data={...})
```

### 错误处理

使用 FastAPI 的 `HTTPException`：

```python
from fastapi import HTTPException

if not transcript:
    raise HTTPException(status_code=404, detail="录音稿不存在")
```

### 新增 Pipeline 的步骤

1. 在 `app/services/` 下创建 `pipeline_xxx.py`
2. 在 `app/routers/pipelines.py` 中注册新端点
3. 在 `app/schemas.py` 中定义输入/输出模型
4. 在 `frontend/src/lib/api.ts` 中添加前端调用函数
5. 在对应前端页面中添加触发按钮
6. 编写测试（`tests/test_pipelines.py`）

---

## 贡献指南

### 代码风格

- **Python**: 遵循 PEP 8，使用 4 空格缩进
- **TypeScript**: 使用项目已配置的 ESLint 规则
- **提交信息**: 使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范

### 提交前检查

```bash
# 后端代码检查
cd backend
pytest

# 前端代码检查
cd frontend
npm run lint
npm run build
```

### 分支策略

- `main`: 稳定分支，仅通过 PR 合并
- `feature/*`: 功能开发分支
- `fix/*`: 缺陷修复分支

### 提交 PR 前请确保

- [ ] 所有测试通过
- [ ] 代码风格符合项目规范
- [ ] 新增功能包含对应测试
- [ ] 文档已更新（如新增 API 端点）
