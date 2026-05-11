"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-05-11 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "recording_transcripts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("filename", sa.String(500), nullable=False),
        sa.Column("file_size", sa.Integer, nullable=False),
        sa.Column("mime_type", sa.String(100), nullable=False),
        sa.Column("raw_text", sa.Text, nullable=False),
        sa.Column("processed_text", sa.Text, nullable=True),
        sa.Column("word_count", sa.Integer, default=0),
        sa.Column("status", sa.Enum("pending", "processing", "completed", "failed", name="processing_status"), nullable=False, server_default="pending"),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.create_table(
        "content_fragments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("transcript_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("recording_transcripts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("fragment_type", sa.String(100), nullable=False),
        sa.Column("category", sa.String(100), nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("score", sa.Float, default=0.0),
        sa.Column("embedding", sa.Text, nullable=True),  # Stored as text for compatibility; pgvector uses VECTOR type
        sa.Column("metadata_json", sa.JSON, default=dict),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("idx_content_fragments_transcript_id", "content_fragments", ["transcript_id"])
    op.create_index("idx_content_fragments_type", "content_fragments", ["fragment_type"])
    op.create_index("idx_content_fragments_category", "content_fragments", ["category"])

    op.create_table(
        "social_media_contents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("transcript_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("recording_transcripts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("platform", sa.String(50), default="xiaohongshu", nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("body", sa.Text, nullable=False),
        sa.Column("image_suggestions", sa.ARRAY(sa.Text), default=list),
        sa.Column("tags", sa.ARRAY(sa.String(100)), default=list),
        sa.Column("score", sa.Float, default=0.0),
        sa.Column("is_published", sa.Boolean, default=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("idx_social_media_transcript_id", "social_media_contents", ["transcript_id"])

    op.create_table(
        "course_modules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("total_lessons", sa.Integer, default=0),
        sa.Column("status", sa.Enum("pending", "processing", "completed", "failed", name="course_status"), nullable=False, server_default="pending"),
        sa.Column("metadata_json", sa.JSON, default=dict),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.create_table(
        "course_lessons",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("course_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("course_modules.id", ondelete="CASCADE"), nullable=False),
        sa.Column("lesson_number", sa.Integer, nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("outline", sa.Text, nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("source_fragment_ids", sa.ARRAY(postgresql.UUID(as_uuid=True)), default=list),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("idx_course_lessons_course_id", "course_lessons", ["course_id"])
    op.create_index("idx_course_lessons_number", "course_lessons", ["course_id", "lesson_number"])

    op.create_table(
        "skill_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("transcript_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("recording_transcripts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("perspective", sa.Enum("interviewer", "candidate", name="skill_perspective"), nullable=False),
        sa.Column("scenario", sa.Text, nullable=False),
        sa.Column("action", sa.Text, nullable=False),
        sa.Column("expected_result", sa.Text, nullable=False),
        sa.Column("generalized", sa.Boolean, default=False),
        sa.Column("embedding", sa.Text, nullable=True),
        sa.Column("similarity_group_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("metadata_json", sa.JSON, default=dict),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("idx_skill_entries_transcript_id", "skill_entries", ["transcript_id"])
    op.create_index("idx_skill_entries_perspective", "skill_entries", ["perspective"])
    op.create_index("idx_skill_entries_similarity_group", "skill_entries", ["similarity_group_id"])


def downgrade() -> None:
    op.drop_index("idx_skill_entries_similarity_group", table_name="skill_entries")
    op.drop_index("idx_skill_entries_perspective", table_name="skill_entries")
    op.drop_index("idx_skill_entries_transcript_id", table_name="skill_entries")
    op.drop_table("skill_entries")
    op.drop_index("idx_course_lessons_number", table_name="course_lessons")
    op.drop_index("idx_course_lessons_course_id", table_name="course_lessons")
    op.drop_table("course_lessons")
    op.drop_table("course_modules")
    op.drop_index("idx_social_media_transcript_id", table_name="social_media_contents")
    op.drop_table("social_media_contents")
    op.drop_index("idx_content_fragments_category", table_name="content_fragments")
    op.drop_index("idx_content_fragments_type", table_name="content_fragments")
    op.drop_index("idx_content_fragments_transcript_id", table_name="content_fragments")
    op.drop_table("content_fragments")
    op.drop_table("recording_transcripts")
    op.execute("DROP TYPE IF EXISTS processing_status")
    op.execute("DROP TYPE IF EXISTS course_status")
    op.execute("DROP TYPE IF EXISTS skill_perspective")
