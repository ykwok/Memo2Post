import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import (
    SocialMediaContent, SkillEntry, CourseModule, CourseLesson, Perspective
)
from app.schemas import (
    StandardResponse, SocialMediaListResponse, SocialMediaItem,
    SkillListResponse, SkillItem, CourseListResponse, CourseItem,
    CourseDetail, CourseLessonItem, SkillFilter,
)
from app.services.vector_store import search_similar_skills

router = APIRouter(tags=["Content Management"])


def _paginated(items, page, per_page, total, item_model):
    return {
        "items": [item_model.model_validate(i) for i in items],
        "page": page,
        "per_page": per_page,
        "total": total,
        "has_more": (page * per_page) < total,
    }


# ==================== Social Media ====================
@router.get("/social-media", response_model=StandardResponse)
async def list_social_media(
    q: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(SocialMediaContent)
    if q:
        search = f"%{q}%"
        query = query.filter(
            func.lower(SocialMediaContent.title).like(func.lower(search))
            | func.lower(SocialMediaContent.body).like(func.lower(search))
        )

    total = query.with_entities(func.count(SocialMediaContent.id)).scalar()
    items = (
        query.order_by(SocialMediaContent.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return StandardResponse(
        success=True,
        data=_paginated(items, page, per_page, total, SocialMediaItem),
    )


# ==================== Skills ====================
@router.get("/skills", response_model=StandardResponse)
async def list_skills(
    perspective: Optional[Perspective] = Query(None),
    q: Optional[str] = Query(None, description="Semantic search query"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    if q:
        # Semantic search via vector similarity
        similar = await search_similar_skills(
            db, q, perspective=perspective.value if perspective else None, top_k=per_page
        )
        skill_ids = [sid for sid, _ in similar]
        if not skill_ids:
            return StandardResponse(
                success=True,
                data=SkillListResponse(items=[], page=page, per_page=per_page, total=0, has_more=False),
            )
        items = db.query(SkillEntry).filter(SkillEntry.id.in_(skill_ids)).all()
        # Preserve similarity order
        order_map = {str(sid): idx for idx, sid in enumerate(skill_ids)}
        items.sort(key=lambda x: order_map.get(str(x.id), 999))
        total = len(items)
        return StandardResponse(
            success=True,
            data=SkillListResponse(
                items=[SkillItem.model_validate(i) for i in items],
                page=page, per_page=per_page, total=total, has_more=False,
            ),
        )

    query = db.query(SkillEntry)
    if perspective:
        query = query.filter(SkillEntry.perspective == perspective)

    total = query.with_entities(func.count(SkillEntry.id)).scalar()
    items = (
        query.order_by(SkillEntry.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return StandardResponse(
        success=True,
        data=_paginated(items, page, per_page, total, SkillItem),
    )


# ==================== Courses ====================
@router.get("/courses", response_model=StandardResponse)
async def list_courses(
    q: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(CourseModule)
    if q:
        search = f"%{q}%"
        query = query.filter(
            func.lower(CourseModule.title).like(func.lower(search))
        )

    total = query.with_entities(func.count(CourseModule.id)).scalar()
    items = (
        query.order_by(CourseModule.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return StandardResponse(
        success=True,
        data=_paginated(items, page, per_page, total, CourseItem),
    )


@router.get("/courses/{course_id}", response_model=StandardResponse)
async def get_course(
    course_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    course = db.query(CourseModule).filter(CourseModule.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")

    lessons = (
        db.query(CourseLesson)
        .filter(CourseLesson.course_id == course_id)
        .order_by(CourseLesson.lesson_number)
        .all()
    )

    detail = CourseDetail(
        id=course.id,
        title=course.title,
        description=course.description,
        total_lessons=course.total_lessons,
        status=course.status,
        created_at=course.created_at,
        updated_at=course.updated_at,
        lessons=[CourseLessonItem.model_validate(l) for l in lessons],
    )
    return StandardResponse(success=True, data=detail)
