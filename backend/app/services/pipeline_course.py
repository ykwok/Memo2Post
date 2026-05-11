import uuid
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import (
    RecordingTranscript, ContentFragment, CourseModule, CourseLesson, ProcessingStatus
)
from app.services.text_preprocessing import preprocess_transcript
from app.services.llm_client import chat_completion_json
from app.schemas import CourseGenerateResult


SYSTEM_PROMPT_OUTLINE = """你是一位课程体系化专家。请基于以下从多次1对1辅导录音中提取的内容片段聚类主题，
设计一套面向应届生求职的体系化课程，包含8-10节课。

要求：
- 课程主题围绕应届生求职核心痛点
- 每节课有清晰的教学目标和内容大纲
- 课程之间要有递进关系，避免重复
- 如果发现内容冲突，请标注并给出调和建议

输出JSON格式:
{
  "title": "课程标题",
  "description": "课程简介",
  "lessons": [
    {
      "lesson_number": 1,
      "title": "课时标题",
      "outline": "课时大纲"
    }
  ],
  "conflicts": [
    {"topic": "冲突主题", "resolution": "调和方案"}
  ]
}
"""

SYSTEM_PROMPT_LESSON_CONTENT = """你是一位求职培训讲师。请根据以下课时大纲和关联内容片段，
撰写详细的逐字讲义内容，要求口语化、有案例、有 actionable 建议。

输出JSON格式:
{
  "content": "完整的讲义内容"
}
"""


def _cluster_fragments(fragments: List[ContentFragment]) -> Dict[int, List[ContentFragment]]:
    """Cluster content fragments using K-Means (TF-IDF fallback if no embeddings)."""
    if len(fragments) < 3:
        return {0: fragments}

    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans

    texts = [f.content for f in fragments]

    # Use TF-IDF for vectorization
    vectorizer = TfidfVectorizer(max_features=min(100, len(texts) * 2), stop_words=None)
    try:
        X = vectorizer.fit_transform(texts)
    except ValueError:
        # fallback if all texts are empty/identical
        return {0: fragments}

    n_clusters = min(max(3, len(fragments) // 5), 10, len(fragments))
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X)

    clusters: Dict[int, List[ContentFragment]] = {}
    for idx, label in enumerate(labels):
        clusters.setdefault(int(label), []).append(fragments[idx])

    return clusters


async def should_auto_trigger(db: Session, topic_tag: Optional[str] = None) -> bool:
    """Check if total processed word count across transcripts exceeds threshold."""
    total_words = db.query(func.sum(RecordingTranscript.word_count)).scalar() or 0
    return total_words > 50000


async def run_course_pipeline(
    db: Session,
    topic_tag: Optional[str] = None,
    auto_trigger: bool = False,
) -> CourseGenerateResult:
    # Verify trigger condition if auto_trigger
    if auto_trigger:
        if not await should_auto_trigger(db):
            raise ValueError("累计内容不足50000字，暂未达到自动生成课程条件")

    # Gather content fragments for course generation
    query = db.query(ContentFragment).filter(ContentFragment.score >= 3)
    if topic_tag:
        query = query.filter(ContentFragment.category.ilike(f"%{topic_tag}%"))
    fragments = query.order_by(ContentFragment.created_at.desc()).limit(200).all()

    if not fragments:
        raise ValueError("没有足够的高质量内容片段用于生成课程")

    # K-Means clustering on content fragments
    clusters = _cluster_fragments(fragments)

    # Build cluster summaries for LLM
    cluster_summaries = []
    for label, frags in sorted(clusters.items()):
        top_frags = frags[:5]
        summary = f"【主题{label + 1}】分类：{', '.join(set(f.category for f in top_frags))}\n"
        summary += "\n".join(f"- {f.content}" for f in top_frags)
        cluster_summaries.append(summary)

    fragments_text = "\n\n".join(cluster_summaries)

    # 1. Generate course outline
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT_OUTLINE},
        {"role": "user", "content": fragments_text[:12000]},
    ]
    result = await chat_completion_json(messages, temperature=0.6)

    title = result.get("title", "未命名课程")
    description = result.get("description", "")
    lessons_data = result.get("lessons", [])
    conflicts = result.get("conflicts", [])

    if len(lessons_data) < 3:
        raise ValueError("有效信息不足，无法生成完整课程")

    # Create course module
    course = CourseModule(
        title=title,
        description=description,
        total_lessons=len(lessons_data),
        status=ProcessingStatus.PROCESSING,
        metadata_json={
            "conflicts": conflicts,
            "auto_triggered": auto_trigger,
            "clusters": len(clusters),
        },
    )
    db.add(course)
    db.flush()

    # 2. Generate lesson content
    created_lessons = []
    sorted_cluster_labels = list(sorted(clusters.keys()))
    for lesson_idx, lesson_data in enumerate(lessons_data):
        lesson_num = lesson_data.get("lesson_number", lesson_idx + 1)
        lesson_title = lesson_data.get("title", f"第{lesson_num}课")
        outline = lesson_data.get("outline", "")

        # Map lesson to cluster (round-robin if more lessons than clusters)
        cluster_label = sorted_cluster_labels[lesson_idx % len(clusters)]
        relevant = clusters.get(cluster_label, [])[:10]
        context = "\n".join(f"- {f.content}" for f in relevant)

        content_messages = [
            {"role": "system", "content": SYSTEM_PROMPT_LESSON_CONTENT},
            {"role": "user", "content": f"课时标题: {lesson_title}\n大纲: {outline}\n\n关联内容:\n{context}"},
        ]
        content_result = await chat_completion_json(content_messages, temperature=0.7)
        lesson_content = content_result.get("content", "")

        lesson = CourseLesson(
            course_id=course.id,
            lesson_number=lesson_num,
            title=lesson_title,
            outline=outline,
            content=lesson_content,
            source_fragment_ids=[str(f.id) for f in relevant],
        )
        db.add(lesson)
        created_lessons.append({
            "id": str(lesson.id),
            "lesson_number": lesson_num,
            "title": lesson_title,
            "outline": outline,
            "content": lesson_content,
        })

    course.status = ProcessingStatus.COMPLETED
    db.commit()

    return CourseGenerateResult(
        course_id=course.id,
        title=title,
        total_lessons=len(created_lessons),
        lessons=created_lessons,
    )
