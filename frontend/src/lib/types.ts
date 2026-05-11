export type ProcessingStatus = 'pending' | 'processing' | 'completed' | 'failed'
export type TranscriptStatus = ProcessingStatus

export interface Transcript {
  id: string
  title: string
  filename: string
  file_size: number
  word_count: number
  status: ProcessingStatus
  created_at: string
  updated_at: string
  raw_text?: string
  processed_text?: string | null
  error_message?: string | null
}

export interface ContentSegment {
  id: string
  transcript_id: string
  topic: string
  content: string
}

export type SocialMediaStatus = 'draft' | 'published' | 'archived'

export interface SocialMediaPost {
  id: string
  transcript_id: string
  platform: string
  title: string
  body: string
  image_suggestions: string[]
  tags: string[]
  score: number
  is_published: boolean
  created_at: string
  updated_at: string
}

export type Perspective = 'interviewer' | 'candidate'

export interface Skill {
  id: string
  transcript_id: string
  perspective: Perspective
  scenario: string
  action: string
  expected_result: string
  generalized: boolean
  created_at: string
}

export interface CourseLesson {
  id: string
  lesson_number: number
  title: string
  outline: string
  content: string
}

export interface Course {
  id: string
  title: string
  description: string | null
  total_lessons: number
  status: ProcessingStatus
  created_at: string
  updated_at: string
}

export interface CourseDetail extends Course {
  lessons: CourseLesson[]
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  per_page: number
  has_more: boolean
}
