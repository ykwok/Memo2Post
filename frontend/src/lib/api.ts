import axios, { AxiosError } from 'axios'
import type {
  Transcript,
  ContentSegment,
  SocialMediaPost,
  Skill,
  Course,
  CourseDetail,
  PaginatedResponse,
  ProcessingStatus,
  Perspective,
} from './types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const client = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

client.interceptors.request.use((config) => {
  // Ensure FormData requests don't have JSON Content-Type
  if (config.data instanceof FormData) {
    delete config.headers['Content-Type']
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response) {
      const data = error.response.data as { detail?: string; error?: { message?: string } }
      const message = data?.detail || data?.error?.message || `请求失败 (${error.response.status})`
      return Promise.reject(new Error(message))
    }
    if (error.request) {
      return Promise.reject(new Error('网络错误，请检查后端服务是否运行'))
    }
    return Promise.reject(new Error(error.message || '未知错误'))
  }
)

function unwrap<T>(response: { data: { success: boolean; data: T; error?: { message?: string } } }): T {
  const payload = response.data
  if (!payload.success) {
    throw new Error(payload.error?.message || '请求失败')
  }
  return payload.data
}

// ---- Transcripts ----

export async function uploadTranscript(file: File, title?: string): Promise<{ transcript_id: string }> {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('title', title || file.name.replace(/\.[^/.]+$/, ''))

  const res = await client.post('/transcripts', formData)
  const data = unwrap<Transcript>(res)
  return { transcript_id: data.id }
}

export async function getTranscripts(
  page = 1,
  perPage = 10,
  q?: string,
  status?: ProcessingStatus
): Promise<PaginatedResponse<Transcript>> {
  const res = await client.get('/transcripts', {
    params: { page, per_page: perPage, q, status },
  })
  return unwrap(res)
}

export async function getTranscript(id: string): Promise<Transcript> {
  const res = await client.get(`/transcripts/${id}`)
  return unwrap(res)
}

export async function deleteTranscript(id: string): Promise<void> {
  await client.delete(`/transcripts/${id}`)
}

// Backend does not expose content fragments by transcript id
export async function getTranscriptSegments(_id: string): Promise<ContentSegment[]> {
  return []
}

// ---- Pipelines ----

export async function generateSocialMedia(transcriptId: string): Promise<void> {
  await client.post('/pipeline/social-media', { transcript_id: transcriptId })
}

export async function extractSkills(transcriptId: string): Promise<void> {
  await client.post('/pipeline/skills', { transcript_id: transcriptId })
}

export async function generateCourse(topicTag?: string, autoTrigger = false): Promise<void> {
  await client.post('/pipeline/course', { topic_tag: topicTag || undefined, auto_trigger: autoTrigger })
}

// ---- Social Media ----

export async function getSocialMediaPosts(
  page = 1,
  perPage = 10,
  q?: string
): Promise<PaginatedResponse<SocialMediaPost>> {
  const res = await client.get('/social-media', {
    params: { page, per_page: perPage, q },
  })
  return unwrap(res)
}

export async function updateSocialMediaPost(
  _id: string,
  _data: Partial<Pick<SocialMediaPost, 'title' | 'body' | 'tags' | 'is_published'>>
): Promise<SocialMediaPost> {
  throw new Error('后端暂未提供编辑接口，该功能待后续实现')
}

// ---- Skills ----

export async function getSkills(
  page = 1,
  perPage = 10,
  q?: string,
  perspective?: Perspective
): Promise<PaginatedResponse<Skill>> {
  const res = await client.get('/skills', {
    params: { page, per_page: perPage, q, perspective },
  })
  return unwrap(res)
}

// ---- Courses ----

export async function getCourses(
  page = 1,
  perPage = 10,
  q?: string
): Promise<PaginatedResponse<Course>> {
  const res = await client.get('/courses', {
    params: { page, per_page: perPage, q },
  })
  return unwrap(res)
}

export async function getCourse(id: string): Promise<CourseDetail> {
  const res = await client.get(`/courses/${id}`)
  return unwrap(res)
}
