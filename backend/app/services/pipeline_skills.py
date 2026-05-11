import uuid
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from app.models import (
    RecordingTranscript, SkillEntry, ProcessingStatus, Perspective
)
from app.services.text_preprocessing import preprocess_transcript
from app.services.llm_client import chat_completion_json
from app.services.vector_store import store_skill_embedding, find_similar_skill_entries
from app.schemas import SkillGenerateResult, SkillExtractResult


SYSTEM_PROMPT_SKILLS = """你是一位求职辅导专家，擅长从1对1课程录音中提炼可复用的Skill能力。
请从以下录音文字中，分别从两个视角提取Skill条目：
1. **interviewer视角**：面试官看重什么、如何评估候选人、常见考察点
2. **candidate视角**：候选人应如何优化简历、准备面试、展示能力

每个Skill条目必须遵循 [场景]-[动作]-[预期结果] 范式，并去除个人隐私信息（人名、公司名、具体日期等），进行泛化处理。

输出JSON格式:
{
  "skills": [
    {
      "perspective": "interviewer",
      "scenario": "场景描述",
      "action": "具体动作/技巧",
      "expected_result": "预期达成的结果"
    }
  ]
}
"""


def _normalize_perspective(p: str) -> Perspective:
    p_lower = p.lower().strip()
    if p_lower in ("interviewer", "面试官"):
        return Perspective.INTERVIEWER
    return Perspective.CANDIDATE


def _merge_skill_fields(target: SkillEntry, duplicate: SkillEntry) -> None:
    """Merge duplicate skill into target skill, combining complementary information."""
    # Merge scenario: append complementary info if not already contained
    if duplicate.scenario and duplicate.scenario not in target.scenario:
        if len(target.scenario) < 200:
            target.scenario = f"{target.scenario}；{duplicate.scenario}"
        elif len(duplicate.scenario) > len(target.scenario):
            target.scenario = duplicate.scenario
    # Merge action
    if duplicate.action and duplicate.action not in target.action:
        if len(target.action) < 200:
            target.action = f"{target.action}；{duplicate.action}"
        elif len(duplicate.action) > len(target.action):
            target.action = duplicate.action
    # Merge expected_result
    if duplicate.expected_result and duplicate.expected_result not in target.expected_result:
        if len(target.expected_result) < 200:
            target.expected_result = f"{target.expected_result}；{duplicate.expected_result}"
        elif len(duplicate.expected_result) > len(target.expected_result):
            target.expected_result = duplicate.expected_result
    # Track merge history (reassign dict to ensure SQLAlchemy detects mutation)
    meta = dict(target.metadata_json or {})
    merged_from = list(meta.get("merged_from", []))
    merged_from.append(str(duplicate.id))
    meta["merged_from"] = merged_from
    target.metadata_json = meta


async def run_skills_pipeline(
    db: Session,
    transcript: RecordingTranscript,
) -> SkillGenerateResult:
    preproc = preprocess_transcript(transcript.raw_text)
    transcript.processed_text = preproc["cleaned_text"]
    transcript.word_count = len(preproc["cleaned_text"])
    transcript.status = ProcessingStatus.PROCESSING
    db.commit()

    try:
        all_skills: List[Dict[str, Any]] = []
        for chunk in preproc["chunks"]:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT_SKILLS},
                {"role": "user", "content": chunk},
            ]
            result = await chat_completion_json(messages, temperature=0.4)
            skills = result.get("skills", [])
            all_skills.extend(skills)

        # Deduplicate by similarity via embeddings
        merged_count = 0
        for sk in all_skills:
            perspective = _normalize_perspective(sk.get("perspective", "candidate"))
            skill = SkillEntry(
                transcript_id=transcript.id,
                perspective=perspective,
                scenario=sk.get("scenario", ""),
                action=sk.get("action", ""),
                expected_result=sk.get("expected_result", ""),
                generalized=True,
            )
            db.add(skill)
            db.flush()

            # Generate embedding and check similarity
            try:
                await store_skill_embedding(
                    db, skill.id, skill.scenario, skill.action, skill.expected_result
                )
                similar_ids = await find_similar_skill_entries(db, skill.id, threshold=0.85)
                if similar_ids:
                    # True merge: merge into first similar skill and delete current duplicate
                    target_id = similar_ids[0]
                    target_skill = db.query(SkillEntry).filter(SkillEntry.id == target_id).first()
                    if target_skill:
                        _merge_skill_fields(target_skill, skill)
                        db.delete(skill)
                        db.flush()
                        merged_count += 1
            except Exception:
                # If embedding or similarity search fails, keep the skill as-is
                pass

        transcript.status = ProcessingStatus.COMPLETED
        db.commit()

        result_skills = [
            SkillExtractResult(
                perspective=sk.perspective,
                scenario=sk.scenario,
                action=sk.action,
                expected_result=sk.expected_result,
            )
            for sk in transcript.skill_entries
        ]

        return SkillGenerateResult(skills=result_skills, merged_count=merged_count)

    except Exception as e:
        transcript.status = ProcessingStatus.FAILED
        transcript.error_message = str(e)[:500]
        db.commit()
        raise
