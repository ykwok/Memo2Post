import uuid
import os
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.database import get_db
from app.models import RecordingTranscript, ProcessingStatus
from app.schemas import (
    StandardResponse, TranscriptDetail, TranscriptListItem,
    TranscriptListResponse, TranscriptCreate, TranscriptUpdate,
)
from app.config import get_settings
from app.services.text_preprocessing import preprocess_transcript

router = APIRouter(tags=["Transcripts"])
settings = get_settings()

ALLOWED_MIME_TYPES = {"text/plain", "text/markdown", "text/x-markdown", "application/octet-stream"}


def _build_list_response(items, page, per_page, total):
    return TranscriptListResponse(
        items=items,
        page=page,
        per_page=per_page,
        total=total,
        has_more=(page * per_page) < total,
    )


@router.post("", response_model=StandardResponse)
async def create_transcript(
    title: str = Form(..., min_length=1, max_length=255),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # Validate file size
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size > max_size:
        raise HTTPException(status_code=413, detail=f"文件大小超过{settings.MAX_UPLOAD_SIZE_MB}MB限制")

    # Validate mime type loosely
    content_type = file.content_type or "text/plain"
    if content_type not in ALLOWED_MIME_TYPES and not file.filename.endswith((".txt", ".md", ".markdown")):
        raise HTTPException(status_code=415, detail="仅支持 TXT 或 Markdown 文件")

    # Read text
    try:
        raw_bytes = await file.read()
        raw_text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="文件编码错误，仅支持 UTF-8")

    if not raw_text.strip():
        raise HTTPException(status_code=422, detail="文件内容为空")

    preproc = preprocess_transcript(raw_text)

    transcript = RecordingTranscript(
        title=title,
        filename=file.filename,
        file_size=file_size,
        mime_type=content_type,
        raw_text=raw_text,
        processed_text=preproc["cleaned_text"],
        word_count=len(preproc["cleaned_text"]),
        status=ProcessingStatus.PENDING,
    )
    db.add(transcript)
    db.commit()
    db.refresh(transcript)

    return StandardResponse(
        success=True,
        data=TranscriptDetail.model_validate(transcript),
    )


@router.get("", response_model=StandardResponse)
async def list_transcripts(
    q: Optional[str] = Query(None, description="Search query"),
    status: Optional[ProcessingStatus] = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(RecordingTranscript)
    if status:
        query = query.filter(RecordingTranscript.status == status)
    if q:
        search = f"%{q}%"
        query = query.filter(
            or_(
                RecordingTranscript.title.ilike(search),
                RecordingTranscript.raw_text.ilike(search),
            )
        )

    total = query.with_entities(func.count(RecordingTranscript.id)).scalar()
    items = (
        query.order_by(RecordingTranscript.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return StandardResponse(
        success=True,
        data=_build_list_response(
            [TranscriptListItem.model_validate(i) for i in items],
            page, per_page, total,
        ),
    )


@router.get("/{transcript_id}", response_model=StandardResponse)
async def get_transcript(
    transcript_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    transcript = db.query(RecordingTranscript).filter(RecordingTranscript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="录音稿不存在")
    return StandardResponse(
        success=True,
        data=TranscriptDetail.model_validate(transcript),
    )


@router.patch("/{transcript_id}", response_model=StandardResponse)
async def update_transcript(
    transcript_id: uuid.UUID,
    payload: TranscriptUpdate,
    db: Session = Depends(get_db),
):
    transcript = db.query(RecordingTranscript).filter(RecordingTranscript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="录音稿不存在")

    if payload.title is not None:
        transcript.title = payload.title

    db.commit()
    db.refresh(transcript)
    return StandardResponse(
        success=True,
        data=TranscriptDetail.model_validate(transcript),
    )


@router.delete("/{transcript_id}", response_model=StandardResponse)
async def delete_transcript(
    transcript_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    transcript = db.query(RecordingTranscript).filter(RecordingTranscript.id == transcript_id).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="录音稿不存在")

    db.delete(transcript)
    db.commit()
    return StandardResponse(success=True, data={"deleted": True})
