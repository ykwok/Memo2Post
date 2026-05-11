# 录音文字收益最大化系统（Memo2Post）

> 将 1 对 1 课程辅导录音文字，通过 AI 自动转化为社交媒体内容、可复用 Skill 库和体系化课程，实现知识资产收益最大化。

---

## 功能介绍

系统围绕三大核心工作流，帮助内容创作者和知识服务者将原始录音稿高效变现：

| 工作流 | 说明 | 产出 |
|--------|------|------|
| **社媒内容生成** | 从录音稿中提取高价值洞察，自动生成小红书风格的社交媒体草稿 | 标题、正文、配图建议、标签 |
| **Skill 提取与去重** | 从面试官 / 候选人双视角提炼可复用技能条目，自动合并相似项 | 结构化 Skill 库（场景-动作-预期结果） |
| **课程体系生成** | 基于积累的内容片段聚类主题，自动生成体系化课程大纲与逐字讲义 | 8-10 节课的完整课程模块 |

---

## 技术栈

### 后端
- **框架**: [FastAPI](https://fastapi.tiangolo.com/)（Python 3.11）
- **ORM**: SQLAlchemy 1.4 + Alembic 数据库迁移
- **数据库**: PostgreSQL 15 + pgvector 向量扩展
- **向量存储**: Qdrant（辅助语义检索）
- **AI / LLM**: OpenAI GPT-4o / GPT-4o-mini + text-embedding-3-small
- **文本处理**: 自定义清洗（去时间戳、填充词）+ 滑动窗口分块
- **聚类**: scikit-learn K-Means（TF-IDF）

### 前端
- **框架**: React 19 + TypeScript
- **构建工具**: Vite 8
- **样式**: Tailwind CSS 4
- **路由**: React Router 7
- **状态管理**: TanStack Query (React Query)
- **图标**: Lucide React

### DevOps
- **容器化**: Docker + Docker Compose（多阶段构建）
- **反向代理**: nginx（前端生产环境）
- **CI/CD**: GitHub Actions（待激活，见 [DEPLOYMENT.md](./DEPLOYMENT.md)）

---

## 快速开始

### 前置条件

- [Docker Engine](https://docs.docker.com/engine/install/) 24.0+
- [Docker Compose](https://docs.docker.com/compose/install/) v2.20+
- 至少 4 GB 可用内存
- 有效的 OpenAI API Key

### 1. 克隆仓库

```bash
git clone https://github.com/ykwok/Memo2Post.git
cd Memo2Post
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 OPENAI_API_KEY 和数据库密码
```

### 3. 启动全部服务

```bash
# 生产模式（推荐用于本地验证）
docker-compose up --build

# 开发模式（支持热重载、源码挂载）
docker-compose -f docker-compose.yml -f docker-compose.override.yml up --build
```

首次启动时，`entrypoint.sh` 会自动：
1. 等待 PostgreSQL 就绪
2. 执行 `alembic upgrade head` 完成数据库迁移
3. 启动 FastAPI 应用

### 4. 访问服务

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端界面 | http://localhost:3000 | React SPA |
| 后端 API | http://localhost:8000 | FastAPI |
| API 文档 | http://localhost:8000/docs | Swagger UI |
| PostgreSQL | localhost:5432 | 数据库 |
| Qdrant | http://localhost:6333 | 向量数据库 Dashboard |

### 5. 停止服务

```bash
# 优雅停止
docker-compose down

# 完全清理（包括数据卷）
docker-compose down -v
```

---

## 项目结构

```
Memo2Post/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── main.py          # FastAPI 应用入口
│   │   ├── config.py        # 配置管理（Pydantic Settings）
│   │   ├── database.py      # SQLAlchemy 引擎与 Session
│   │   ├── models.py        # 5 个数据实体（SQLAlchemy ORM）
│   │   ├── schemas.py       # Pydantic 请求/响应模型
│   │   ├── dependencies.py  # FastAPI 依赖注入
│   │   ├── routers/
│   │   │   ├── transcripts.py   # 录音稿 CRUD + 上传
│   │   │   ├── content.py       # 社媒 / Skill / 课程查询
│   │   │   └── pipelines.py     # 3 条 AI Pipeline 触发
│   │   └── services/
│   │       ├── text_preprocessing.py   # 文本清洗与分块
│   │       ├── llm_client.py           # OpenAI 封装（Chat + Embedding）
│   │       ├── vector_store.py         # pgvector 向量操作
│   │       ├── pipeline_social_media.py # 社媒内容生成 Pipeline
│   │       ├── pipeline_skills.py       # Skill 提取与去重 Pipeline
│   │       └── pipeline_course.py       # 课程生成 Pipeline
│   ├── alembic/             # 数据库迁移
│   ├── tests/               # 单元测试（pytest）
│   ├── Dockerfile           # 多阶段构建（目标 < 200 MB）
│   └── requirements.txt
├── frontend/                # React 前端
│   ├── src/
│   │   ├── App.tsx          # 路由配置（7 个页面）
│   │   ├── lib/
│   │   │   ├── api.ts       # Axios 封装 + API 调用
│   │   │   ├── types.ts     # TypeScript 类型定义
│   │   │   └── utils.ts     # 工具函数
│   │   ├── components/
│   │   │   └── Layout.tsx   # 侧边栏布局
│   │   └── pages/
│   │       ├── Upload.tsx           # 文件上传
│   │       ├── Transcripts.tsx      # 录音稿列表
│   │       ├── TranscriptDetail.tsx # 录音稿详情 + Pipeline 触发
│   │       ├── SocialMedia.tsx      # 社媒内容管理
│   │       ├── Skills.tsx           # Skill 库浏览与搜索
│   │       └── Courses.tsx          # 课程体系管理与查看
│   ├── Dockerfile           # 多阶段构建（目标 < 50 MB）
│   └── package.json
├── scripts/                 # 启动与运维脚本
├── docker-compose.yml       # 生产编排
├── docker-compose.override.yml  # 开发模式覆盖
├── .env.example             # 环境变量模板
├── DEPLOYMENT.md            # 部署与运维文档
└── docs/                    # 系统文档
    ├── api.md               # API 文档
    ├── user-guide.md        # 用户手册
    └── developer-guide.md   # 开发者指南
```

---

## 数据实体

系统包含 5 个核心数据实体：

| 实体 | 说明 | 关联 |
|------|------|------|
| `RecordingTranscript` | 录音文字稿（原始文本、处理后文本、状态） | 1:N → ContentFragment, SocialMediaContent, SkillEntry |
| `ContentFragment` | 内容片段（洞察提取结果，含向量嵌入） | N:1 → RecordingTranscript |
| `SocialMediaContent` | 社交媒体草稿（标题、正文、标签、配图建议） | N:1 → RecordingTranscript |
| `SkillEntry` | 技能条目（场景-动作-预期结果，双视角） | N:1 → RecordingTranscript |
| `CourseModule` / `CourseLesson` | 课程模块与课时（大纲 + 逐字讲义） | 1:N → CourseLesson |

---

## 文档索引

| 文档 | 说明 |
|------|------|
| [docs/api.md](./docs/api.md) | 11 个 API 端点的完整说明（路径、方法、参数、响应示例） |
| [docs/user-guide.md](./docs/user-guide.md) | 面向终端用户的操作指南 |
| [docs/developer-guide.md](./docs/developer-guide.md) | 本地开发环境搭建、项目结构、贡献指南 |
| [DEPLOYMENT.md](./DEPLOYMENT.md) | 生产环境部署方案（Cloud Run / VPS / K8s） |

---

## License

MIT
