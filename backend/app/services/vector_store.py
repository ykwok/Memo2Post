from typing import List, Optional, Tuple
import uuid
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.services.llm_client import get_embedding


async def store_fragment_embedding(
    db: Session,
    fragment_id: uuid.UUID,
    content: str,
) -> None:
    embedding = await get_embedding(content)
    db.execute(
        text(
            "UPDATE content_fragments SET embedding = :embedding WHERE id = :id"
        ),
        {"embedding": str(embedding), "id": str(fragment_id)},
    )
    db.commit()


async def store_skill_embedding(
    db: Session,
    skill_id: uuid.UUID,
    scenario: str,
    action: str,
    expected_result: str,
) -> None:
    text_repr = f"场景: {scenario}\n动作: {action}\n预期结果: {expected_result}"
    embedding = await get_embedding(text_repr)
    db.execute(
        text(
            "UPDATE skill_entries SET embedding = :embedding WHERE id = :id"
        ),
        {"embedding": str(embedding), "id": str(skill_id)},
    )
    db.commit()


async def search_similar_skills(
    db: Session,
    query_text: str,
    perspective: Optional[str] = None,
    top_k: int = 10,
    threshold: float = 0.85,
) -> List[Tuple[uuid.UUID, float]]:
    embedding = await get_embedding(query_text)
    perspective_filter = ""
    params: dict = {"embedding": str(embedding), "threshold": threshold, "top_k": top_k}
    if perspective:
        perspective_filter = "AND perspective = :perspective"
        params["perspective"] = perspective

    sql = text(f"""
        SELECT id, 1 - (embedding <=> :embedding::vector) AS similarity
        FROM skill_entries
        WHERE embedding IS NOT NULL
        {perspective_filter}
        AND 1 - (embedding <=> :embedding::vector) >= :threshold
        ORDER BY embedding <=> :embedding::vector
        LIMIT :top_k
    """)
    result = db.execute(sql, params)
    rows = result.fetchall()
    return [(uuid.UUID(row[0]), float(row[1])) for row in rows]


async def find_similar_skill_entries(
    db: Session,
    skill_id: uuid.UUID,
    threshold: float = 0.85,
) -> List[uuid.UUID]:
    sql = text("""
        SELECT id, 1 - (embedding <=> target_embedding) AS similarity
        FROM skill_entries,
        LATERAL (SELECT embedding AS target_embedding FROM skill_entries WHERE id = :id) t
        WHERE id != :id
        AND embedding IS NOT NULL
        AND 1 - (embedding <=> target_embedding) >= :threshold
    """)
    result = db.execute(sql, {"id": str(skill_id), "threshold": threshold})
    rows = result.fetchall()
    return [uuid.UUID(row[0]) for row in rows]
