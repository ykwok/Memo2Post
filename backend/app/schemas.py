from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
import uuid

from app.models import ProcessingStatus, Perspective


# ==================== Common ====================
class PaginatedResponse(BaseModel):
    page: int = 1
    per_page: int = 20
    total: int = 0
    has_more: bool = False


class StandardResponse(BaseModel):
    success: bool = True
    data: Optional[Any] = None
    meta: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None


# ==================== RecordingTranscript ====================
class TranscriptCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)


class TranscriptUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)


class TranscriptListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    filename: str
    file_size: int
    word_count: int
    status: ProcessingStatus
    created_at: datetime
    updated_at: datetime


class TranscriptDetail(TranscriptListItem):
    model_config = ConfigDict(from_attributes=True)

    mime_type: str
    raw_text: str
    processed_text: Optional[str] = None
    error_message: Optional[str] = None


class TranscriptListResponse(PaginatedResponse):
    items: List[TranscriptListItem]


# ==================== ContentFragment ====================
class ContentFragmentItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    transcript_id: uuid.UUID
    fragment_type: str
    category: str
    content: str
    score: float
    created_at: datetime


# ==================== SocialMediaContent ====================
class SocialMediaItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    transcript_id: uuid.UUID
    platform: str
    title: str
    body: str
    image_suggestions: List[str]
    tags: List[str]
    score: float
    is_published: bool
    created_at: datetime


class SocialMediaListResponse(PaginatedResponse):
    items: List[SocialMediaItem]


class SocialMediaDraft(BaseModel):
    title: str
    body: str
    image_suggestions: List[str]
    tags: List[str]
    score: float


class SocialMediaGenerateResult(BaseModel):
    drafts: List[SocialMediaDraft]


# ==================== SkillEntry ====================
class SkillItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    transcript_id: uuid.UUID
    perspective: Perspective
    scenario: str
    action: str
    expected_result: str
    generalized: bool
    similarity_group_id: Optional[uuid.UUID] = None
    created_at: datetime


class SkillListResponse(PaginatedResponse):
    items: List[SkillItem]


class SkillExtractResult(BaseModel):
    perspective: Perspective
    scenario: str
    action: str
    expected_result: str


class SkillGenerateResult(BaseModel):
    skills: List[SkillExtractResult]
    merged_count: int = 0


# ==================== Course ====================
class CourseLessonItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lesson_number: int
    title: str
    outline: str
    content: str


class CourseItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: Optional[str] = None
    total_lessons: int
    status: ProcessingStatus
    created_at: datetime
    updated_at: datetime


class CourseDetail(CourseItem):
    model_config = ConfigDict(from_attributes=True)

    lessons: List[CourseLessonItem]


class CourseListResponse(PaginatedResponse):
    items: List[CourseItem]


class CourseGenerateResult(BaseModel):
    course_id: uuid.UUID
    title: str
    total_lessons: int
    lessons: List[Dict[str, Any]]


# ==================== Pipeline Inputs ====================
class PipelineSocialMediaInput(BaseModel):
    transcript_id: uuid.UUID


class PipelineSkillsInput(BaseModel):
    transcript_id: uuid.UUID


class PipelineCourseInput(BaseModel):
    topic_tag: Optional[str] = None
    auto_trigger: bool = False


# ==================== Search / Filter ====================
class SkillFilter(BaseModel):
    perspective: Optional[Perspective] = None
    query: Optional[str] = None
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)
