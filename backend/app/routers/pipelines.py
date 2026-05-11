import uuid
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RecordingTranscript, ProcessingStatus
from app.schemas import (
    StandardResponse, PipelineSocialMediaInput, PipelineSkillsInput,
    PipelineCourseInput, SocialMediaGenerateResult, SkillGenerateResult,
    CourseGenerateResult,
)
from app.services.pipeline_social_media import run_social_media_pipeline
from app.services.pipeline_skills import run_skills_pipeline
from app.services.pipeline_course import run_course_pipeline

router = APIRouter(tags=["Pipelines"])


@router.post("/social-media", response_model=StandardResponse)
async def pipeline_social_media(
    payload: PipelineSocialMediaInput,
    db: Session = Depends(get_db),
):
    transcript = db.query(RecordingTranscript).filter(
        RecordingTranscript.id == payload.transcript_id
    ).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="录音稿不存在")

    if transcript.status == ProcessingStatus.PROCESSING:
        raise HTTPException(status_code=409, detail="该录音稿正在处理中")

    try:
        result = await run_social_media_pipeline(db, transcript)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)[:200]}")

    return StandardResponse(success=True, data=result)


@router.post("/skills", response_model=StandardResponse)
async def pipeline_skills(
    payload: PipelineSkillsInput,
    db: Session = Depends(get_db),
):
    transcript = db.query(RecordingTranscript).filter(
        RecordingTranscript.id == payload.transcript_id
    ).first()
    if not transcript:
        raise HTTPException(status_code=404, detail="录音稿不存在")

    if transcript.status == ProcessingStatus.PROCESSING:
        raise HTTPException(status_code=409, detail="该录音稿正在处理中")

    try:
        result = await run_skills_pipeline(db, transcript)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)[:200]}")

    return StandardResponse(success=True, data=result)


@router.post("/course", response_model=StandardResponse)
async def pipeline_course(
    payload: PipelineCourseInput,
    db: Session = Depends(get_db),
):
    try:
        result = await run_course_pipeline(
            db,
            topic_tag=payload.topic_tag,
            auto_trigger=payload.auto_trigger,
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)[:200]}")

    return StandardResponse(success=True, data=result)
