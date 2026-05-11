import enum
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, DateTime, Integer, Float,
    ForeignKey, Enum, JSON, Boolean, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.types import UserDefinedType
import uuid

from app.database import Base


# Fallback Vector type for non-pgvector environments (e.g. SQLite in tests)
class Vector(UserDefinedType):
    def __init__(self, dim=None):
        self.dim = dim

    def get_col_spec(self, **kw):
        if self.dim is not None:
            return f"VECTOR({self.dim})"
        return "VECTOR"

    def bind_processor(self, dialect):
        def process(value):
            if value is None:
                return None
            return str(value)
        return process

    def result_processor(self, dialect, coltype):
        def process(value):
            if value is None:
                return None
            # Parse string representation of vector
            if isinstance(value, str):
                import json
                try:
                    return json.loads(value)
                except Exception:
                    # Try parsing pgvector default format {1,2,3}
                    value = value.strip("{}[]")
                    return [float(x) for x in value.split(",") if x]
            return value
        return process


try:
    from pgvector.sqlalchemy import Vector as PGVector
    VectorType = PGVector
except ImportError:
    VectorType = Vector


class ProcessingStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Perspective(str, enum.Enum):
    INTERVIEWER = "interviewer"
    CANDIDATE = "candidate"


class RecordingTranscript(Base):
    __tablename__ = "recording_transcripts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    filename = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=False)
    raw_text = Column(Text, nullable=False)
    processed_text = Column(Text, nullable=True)
    word_count = Column(Integer, default=0)
    status = Column(
        Enum(ProcessingStatus, name="processing_status"),
        default=ProcessingStatus.PENDING,
        nullable=False,
    )
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    content_fragments = relationship("ContentFragment", back_populates="transcript", cascade="all, delete-orphan")
    social_media_contents = relationship("SocialMediaContent", back_populates="transcript", cascade="all, delete-orphan")
    skill_entries = relationship("SkillEntry", back_populates="transcript", cascade="all, delete-orphan")


class ContentFragment(Base):
    __tablename__ = "content_fragments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transcript_id = Column(UUID(as_uuid=True), ForeignKey("recording_transcripts.id", ondelete="CASCADE"), nullable=False)
    fragment_type = Column(String(100), nullable=False)
    category = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    score = Column(Float, default=0.0)
    embedding = Column(VectorType(1536), nullable=True)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    transcript = relationship("RecordingTranscript", back_populates="content_fragments")

    __table_args__ = (
        Index("idx_content_fragments_transcript_id", "transcript_id"),
        Index("idx_content_fragments_type", "fragment_type"),
        Index("idx_content_fragments_category", "category"),
    )


class SocialMediaContent(Base):
    __tablename__ = "social_media_contents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transcript_id = Column(UUID(as_uuid=True), ForeignKey("recording_transcripts.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(50), default="xiaohongshu", nullable=False)
    title = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    image_suggestions = Column(JSON, default=list)
    tags = Column(JSON, default=list)
    score = Column(Float, default=0.0)
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    transcript = relationship("RecordingTranscript", back_populates="social_media_contents")

    __table_args__ = (
        Index("idx_social_media_transcript_id", "transcript_id"),
    )


class CourseModule(Base):
    __tablename__ = "course_modules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    total_lessons = Column(Integer, default=0)
    status = Column(
        Enum(ProcessingStatus, name="course_status"),
        default=ProcessingStatus.PENDING,
        nullable=False,
    )
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    lessons = relationship("CourseLesson", back_populates="course", cascade="all, delete-orphan")


class CourseLesson(Base):
    __tablename__ = "course_lessons"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id = Column(UUID(as_uuid=True), ForeignKey("course_modules.id", ondelete="CASCADE"), nullable=False)
    lesson_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    outline = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    source_fragment_ids = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    course = relationship("CourseModule", back_populates="lessons")

    __table_args__ = (
        Index("idx_course_lessons_course_id", "course_id"),
        Index("idx_course_lessons_number", "course_id", "lesson_number"),
    )


class SkillEntry(Base):
    __tablename__ = "skill_entries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transcript_id = Column(UUID(as_uuid=True), ForeignKey("recording_transcripts.id", ondelete="CASCADE"), nullable=False)
    perspective = Column(
        Enum(Perspective, name="skill_perspective"),
        nullable=False,
    )
    scenario = Column(Text, nullable=False)
    action = Column(Text, nullable=False)
    expected_result = Column(Text, nullable=False)
    generalized = Column(Boolean, default=False)
    embedding = Column(VectorType(1536), nullable=True)
    similarity_group_id = Column(UUID(as_uuid=True), nullable=True)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    transcript = relationship("RecordingTranscript", back_populates="skill_entries")

    __table_args__ = (
        Index("idx_skill_entries_transcript_id", "transcript_id"),
        Index("idx_skill_entries_perspective", "perspective"),
        Index("idx_skill_entries_similarity_group", "similarity_group_id"),
    )
