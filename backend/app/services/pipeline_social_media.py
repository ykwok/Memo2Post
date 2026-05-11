import json
import uuid
from typing import List
from sqlalchemy.orm import Session

from app.models import (
    RecordingTranscript, ContentFragment, SocialMediaContent, ProcessingStatus
)
from app.services.text_preprocessing import preprocess_transcript
from app.services.llm_client import chat_completion_json
from app.services.vector_store import store_fragment_embedding
from app.schemas import SocialMediaGenerateResult, SocialMediaDraft


SYSTEM_PROMPT_INSIGHT = """你是一位资深内容分析师，擅长从1对1课程辅导录音文字中提取有价值的信息。
请对以下文本进行洞察提取，找出对应届生求职有帮助的知识点、技巧、误区等。
对每个洞察进行打分（1-5分，5分最有价值），只保留≥3分的洞察。

输出JSON格式:
{
  "insights": [
    {"content": "洞察内容", "category": "分类标签", "score": 4}
  ]
}
"""

SYSTEM_PROMPT_XIAOHONGSHU = """你是一位小红书爆款内容写手，目标读者是正在准备求职的应届生。
请基于以下洞察列表，生成3-5条小红书风格的内容草稿。
每条草稿需包含：标题（吸引人、有emoji）、正文（口语化、实用干货）、配图建议、标签（5-10个相关标签）。

输出JSON格式:
{
  "drafts": [
    {
      "title": "标题",
      "body": "正文内容",
      "image_suggestions": ["配图建议1", "配图建议2"],
      "tags": ["标签1", "标签2"],
      "score": 4.5
    }
  ]
}
"""


async def run_social_media_pipeline(
    db: Session,
    transcript: RecordingTranscript,
) -> SocialMediaGenerateResult:
    # 1. Preprocess text
    preproc = preprocess_transcript(transcript.raw_text)
    transcript.processed_text = preproc["cleaned_text"]
    transcript.word_count = len(preproc["cleaned_text"])
    transcript.status = ProcessingStatus.PROCESSING
    db.commit()

    try:
        # 2. Extract insights from each chunk
        all_insights = []
        for chunk in preproc["chunks"]:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT_INSIGHT},
                {"role": "user", "content": chunk},
            ]
            result = await chat_completion_json(messages, temperature=0.5)
            insights = result.get("insights", [])
            for ins in insights:
                if ins.get("score", 0) >= 3:
                    all_insights.append(ins)

        # 3. Store content fragments
        for ins in all_insights:
            frag = ContentFragment(
                transcript_id=transcript.id,
                fragment_type="insight",
                category=ins.get("category", "general"),
                content=ins["content"],
                score=float(ins.get("score", 3)),
            )
            db.add(frag)
            db.flush()
            # async embedding
            try:
                await store_fragment_embedding(db, frag.id, frag.content)
            except Exception:
                db.rollback()
                # continue without embedding

        db.commit()

        # 4. Generate Xiaohongshu drafts
        insights_text = "\n".join(
            f"- [{i['category']}] {i['content']} (score: {i['score']})"
            for i in all_insights
        )
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT_XIAOHONGSHU},
            {"role": "user", "content": f"以下是从课程录音中提取的洞察：\n{insights_text}"},
        ]
        result = await chat_completion_json(messages, temperature=0.8)
        drafts_data = result.get("drafts", [])

        drafts: List[SocialMediaDraft] = []
        for d in drafts_data:
            draft = SocialMediaDraft(
                title=d.get("title", ""),
                body=d.get("body", ""),
                image_suggestions=d.get("image_suggestions", []),
                tags=d.get("tags", []),
                score=float(d.get("score", 3)),
            )
            drafts.append(draft)

            sm = SocialMediaContent(
                transcript_id=transcript.id,
                title=draft.title,
                body=draft.body,
                image_suggestions=draft.image_suggestions,
                tags=draft.tags,
                score=draft.score,
            )
            db.add(sm)

        transcript.status = ProcessingStatus.COMPLETED
        db.commit()

        if not drafts:
            transcript.status = ProcessingStatus.FAILED
            transcript.error_message = "有效信息不足，无法生成社交媒体内容"
            db.commit()
            raise ValueError("有效信息不足，无法生成社交媒体内容")

        return SocialMediaGenerateResult(drafts=drafts)

    except Exception as e:
        transcript.status = ProcessingStatus.FAILED
        transcript.error_message = str(e)[:500]
        db.commit()
        raise
