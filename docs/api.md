# API 文档

> 本文档覆盖录音文字收益最大化系统的全部 11 个 API 端点。所有接口均返回统一的 `StandardResponse` 包装格式。

---

## 通用说明

### Base URL

```
http://localhost:8000/api/v1
```

### 统一响应格式

```json
{
  "success": true,
  "data": { ... },
  "meta": null,
  "error": null
}
```

错误时：

```json
{
  "success": false,
  "data": null,
  "meta": null,
  "error": { "message": "错误描述" }
}
```

### 分页格式

```json
{
  "items": [...],
  "page": 1,
  "per_page": 20,
  "total": 100,
  "has_more": true
}
```

---

## 1. 上传录音稿

### `POST /transcripts`

上传 TXT 或 Markdown 格式的录音文字稿。

#### 请求参数（multipart/form-data）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `title` | string | ✅ | 录音稿标题，1-255 字符 |
| `file` | file | ✅ | 文件内容，仅支持 `.txt` / `.md` / `.markdown`，最大 20MB |

#### 响应示例（成功）

```json
{
  "success": true,
  "data": {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "title": "面试辅导第1期",
    "filename": "interview_01.txt",
    "file_size": 15234,
    "mime_type": "text/plain",
    "raw_text": "原始录音文字内容...",
    "processed_text": "清洗后的文字内容...",
    "word_count": 4520,
    "status": "pending",
    "error_message": null,
    "created_at": "2026-05-11T10:00:00Z",
    "updated_at": "2026-05-11T10:00:00Z"
  }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 400 | 文件编码错误（仅支持 UTF-8） |
| 413 | 文件大小超过 20MB 限制 |
| 415 | 不支持的文件格式 |
| 422 | 文件内容为空 |

---

## 2. 查询录音稿列表

### `GET /transcripts`

支持分页、状态筛选和全文搜索。

#### 请求参数（Query）

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `q` | string | ❌ | — | 搜索关键词（匹配标题和正文） |
| `status` | string | ❌ | — | 状态筛选：`pending` / `processing` / `completed` / `failed` |
| `page` | int | ❌ | 1 | 页码，≥1 |
| `per_page` | int | ❌ | 20 | 每页条数，1-100 |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "title": "面试辅导第1期",
        "filename": "interview_01.txt",
        "file_size": 15234,
        "word_count": 4520,
        "status": "completed",
        "created_at": "2026-05-11T10:00:00Z",
        "updated_at": "2026-05-11T10:05:00Z"
      }
    ],
    "page": 1,
    "per_page": 20,
    "total": 1,
    "has_more": false
  }
}
```

---

## 3. 获取录音稿详情

### `GET /transcripts/{transcript_id}`

获取单条录音稿的完整信息，包括原始文本和处理后文本。

#### 路径参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `transcript_id` | UUID | 录音稿 ID |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "title": "面试辅导第1期",
    "filename": "interview_01.txt",
    "file_size": 15234,
    "mime_type": "text/plain",
    "raw_text": "原始录音文字内容...",
    "processed_text": "清洗后的文字内容...",
    "word_count": 4520,
    "status": "completed",
    "error_message": null,
    "created_at": "2026-05-11T10:00:00Z",
    "updated_at": "2026-05-11T10:05:00Z"
  }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 404 | 录音稿不存在 |

---

## 4. 更新录音稿

### `PATCH /transcripts/{transcript_id}`

更新录音稿的标题等信息。

#### 路径参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `transcript_id` | UUID | 录音稿 ID |

#### 请求体（JSON）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `title` | string | ❌ | 新标题，1-255 字符 |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "title": "更新后的标题",
    "filename": "interview_01.txt",
    "file_size": 15234,
    "word_count": 4520,
    "status": "completed",
    "created_at": "2026-05-11T10:00:00Z",
    "updated_at": "2026-05-11T10:10:00Z"
  }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 404 | 录音稿不存在 |

---

## 5. 删除录音稿

### `DELETE /transcripts/{transcript_id}`

删除录音稿及其关联的所有内容（级联删除）。

#### 路径参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `transcript_id` | UUID | 录音稿 ID |

#### 响应示例

```json
{
  "success": true,
  "data": { "deleted": true }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 404 | 录音稿不存在 |

---

## 6. 触发社媒内容生成 Pipeline

### `POST /pipeline/social-media`

对指定录音稿执行社媒内容生成：文本清洗 → 洞察提取 → 小红书草稿生成。

#### 请求体（JSON）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `transcript_id` | UUID | ✅ | 录音稿 ID |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "drafts": [
      {
        "title": "🎯 应届生面试必看！这3个技巧让我拿到大厂offer",
        "body": "正文内容...",
        "image_suggestions": ["面试场景图", "offer截图"],
        "tags": ["面试技巧", "应届生求职", "大厂面试"],
        "score": 4.5
      }
    ]
  }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 404 | 录音稿不存在 |
| 409 | 该录音稿正在处理中 |
| 422 | 有效信息不足，无法生成 |
| 500 | AI 处理失败 |

---

## 7. 触发 Skill 提取 Pipeline

### `POST /pipeline/skills`

对指定录音稿执行 Skill 提取：双视角（interviewer / candidate）提取 → 向量化 → 相似去重合并。

#### 请求体（JSON）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `transcript_id` | UUID | ✅ | 录音稿 ID |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "skills": [
      {
        "perspective": "interviewer",
        "scenario": "技术面试中评估候选人的项目经验",
        "action": "使用 STAR 法则引导候选人描述项目背景、任务、行动和结果",
        "expected_result": "候选人能清晰展示问题解决能力和技术深度"
      },
      {
        "perspective": "candidate",
        "scenario": "准备技术面试的项目介绍环节",
        "action": "提前用 STAR 法则梳理 2-3 个核心项目，准备量化成果",
        "expected_result": "面试时能流畅、有逻辑地展示项目价值"
      }
    ],
    "merged_count": 3
  }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 404 | 录音稿不存在 |
| 409 | 该录音稿正在处理中 |
| 500 | AI 处理失败 |

---

## 8. 触发课程生成 Pipeline

### `POST /pipeline/course`

基于系统中积累的高质量内容片段，自动生成体系化课程。

#### 请求体（JSON）

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `topic_tag` | string | ❌ | — | 主题筛选标签，只使用该分类下的内容片段 |
| `auto_trigger` | bool | ❌ | false | 是否自动触发（需累计字数 > 50000） |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "course_id": "b2c3d4e5-f6a7-8901-bcde-f23456789012",
    "title": "应届生求职通关课",
    "total_lessons": 8,
    "lessons": [
      {
        "id": "c3d4e5f6-a7b8-9012-cdef-345678901234",
        "lesson_number": 1,
        "title": "简历优化：让HR一眼记住你",
        "outline": "本课讲解简历撰写的核心原则...",
        "content": "完整的逐字讲义内容..."
      }
    ]
  }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 422 | 累计内容不足 50000 字（auto_trigger 时）/ 没有足够的高质量内容片段 |
| 500 | AI 处理失败 |

---

## 9. 查询社媒内容列表

### `GET /social-media`

查询所有生成的社交媒体草稿，支持分页和搜索。

#### 请求参数（Query）

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `q` | string | ❌ | — | 搜索关键词（匹配标题和正文） |
| `page` | int | ❌ | 1 | 页码 |
| `per_page` | int | ❌ | 20 | 每页条数，1-100 |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "d4e5f6a7-b8c9-0123-defa-456789012345",
        "transcript_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "platform": "xiaohongshu",
        "title": "🎯 应届生面试必看！",
        "body": "正文内容...",
        "image_suggestions": ["面试场景图"],
        "tags": ["面试技巧", "应届生求职"],
        "score": 4.5,
        "is_published": false,
        "created_at": "2026-05-11T10:05:00Z"
      }
    ],
    "page": 1,
    "per_page": 20,
    "total": 5,
    "has_more": false
  }
}
```

---

## 10. 查询 Skill 列表

### `GET /skills`

查询 Skill 库，支持按视角筛选和语义搜索。

#### 请求参数（Query）

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `perspective` | string | ❌ | — | 视角筛选：`interviewer` / `candidate` |
| `q` | string | ❌ | — | 语义搜索关键词（通过向量相似度检索） |
| `page` | int | ❌ | 1 | 页码 |
| `per_page` | int | ❌ | 20 | 每页条数，1-100 |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "e5f6a7b8-c9d0-1234-efab-567890123456",
        "transcript_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "perspective": "interviewer",
        "scenario": "技术面试中评估候选人的项目经验",
        "action": "使用 STAR 法则引导候选人描述项目",
        "expected_result": "候选人能清晰展示问题解决能力",
        "generalized": true,
        "similarity_group_id": null,
        "created_at": "2026-05-11T10:05:00Z"
      }
    ],
    "page": 1,
    "per_page": 20,
    "total": 12,
    "has_more": true
  }
}
```

---

## 11. 查询课程列表与详情

### `GET /courses`

查询所有课程模块列表，支持分页和搜索。

#### 请求参数（Query）

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `q` | string | ❌ | — | 搜索关键词（匹配课程标题） |
| `page` | int | ❌ | 1 | 页码 |
| `per_page` | int | ❌ | 20 | 每页条数，1-100 |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "b2c3d4e5-f6a7-8901-bcde-f23456789012",
        "title": "应届生求职通关课",
        "description": "基于50+场1对1辅导录音提炼的体系化课程",
        "total_lessons": 8,
        "status": "completed",
        "created_at": "2026-05-11T10:00:00Z",
        "updated_at": "2026-05-11T10:30:00Z"
      }
    ],
    "page": 1,
    "per_page": 20,
    "total": 2,
    "has_more": false
  }
}
```

---

### `GET /courses/{course_id}`

获取课程详情，包含全部课时内容。

#### 路径参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `course_id` | UUID | 课程 ID |

#### 响应示例

```json
{
  "success": true,
  "data": {
    "id": "b2c3d4e5-f6a7-8901-bcde-f23456789012",
    "title": "应届生求职通关课",
    "description": "基于50+场1对1辅导录音提炼的体系化课程",
    "total_lessons": 8,
    "status": "completed",
    "created_at": "2026-05-11T10:00:00Z",
    "updated_at": "2026-05-11T10:30:00Z",
    "lessons": [
      {
        "id": "c3d4e5f6-a7b8-9012-cdef-345678901234",
        "lesson_number": 1,
        "title": "简历优化：让HR一眼记住你",
        "outline": "本课讲解简历撰写的核心原则...",
        "content": "完整的逐字讲义内容..."
      }
    ]
  }
}
```

#### 错误码

| HTTP | 说明 |
|------|------|
| 404 | 课程不存在 |

---

## 附录：ProcessingStatus 枚举

| 值 | 说明 |
|----|------|
| `pending` | 待处理 |
| `processing` | 处理中 |
| `completed` | 已完成 |
| `failed` | 失败 |

## 附录：Perspective 枚举

| 值 | 说明 |
|----|------|
| `interviewer` | 面试官视角 |
| `candidate` | 候选人视角 |
