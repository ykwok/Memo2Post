from unittest.mock import patch, AsyncMock
import io
import uuid
from app.models import RecordingTranscript, ProcessingStatus, ContentFragment, SocialMediaContent, SkillEntry, Perspective


def test_pipeline_social_media_success(client, db_session):
    t = RecordingTranscript(
        title="Social Test",
        filename="social.txt",
        file_size=100,
        mime_type="text/plain",
        raw_text="面试官说应届生简历应该突出项目经验。",
        status=ProcessingStatus.PENDING,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    mock_insight = {
        "insights": [
            {"content": "应届生简历要突出项目经验", "category": "简历", "score": 4}
        ]
    }
    mock_drafts = {
        "drafts": [
            {
                "title": "简历技巧🔥",
                "body": "应届生简历要突出项目经验...",
                "image_suggestions": ["对比图"],
                "tags": ["简历", "应届生"],
                "score": 4.5,
            }
        ]
    }

    with patch("app.services.pipeline_social_media.chat_completion_json", new_callable=AsyncMock) as mock_llm:
        mock_llm.side_effect = [mock_insight, mock_drafts]
        resp = client.post("/api/v1/pipeline/social-media", json={"transcript_id": str(t.id)})

    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert len(body["data"]["drafts"]) >= 1


def test_pipeline_skills_success(client, db_session):
    t = RecordingTranscript(
        title="Skill Test",
        filename="skill.txt",
        file_size=100,
        mime_type="text/plain",
        raw_text="候选人应该使用STAR法则回答行为面试问题。",
        status=ProcessingStatus.PENDING,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    mock_skills = {
        "skills": [
            {
                "perspective": "candidate",
                "scenario": "行为面试",
                "action": "使用STAR法则组织答案",
                "expected_result": "回答结构清晰、有说服力",
            }
        ]
    }

    with patch("app.services.pipeline_skills.chat_completion_json", new_callable=AsyncMock) as mock_llm, \
         patch("app.services.pipeline_skills.store_skill_embedding", new_callable=AsyncMock), \
         patch("app.services.pipeline_skills.find_similar_skill_entries", new_callable=AsyncMock, return_value=[]):
        mock_llm.return_value = mock_skills
        resp = client.post("/api/v1/pipeline/skills", json={"transcript_id": str(t.id)})

    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert len(body["data"]["skills"]) >= 1


def test_pipeline_course_not_enough_content(client, db_session):
    resp = client.post("/api/v1/pipeline/course", json={"auto_trigger": True})
    assert resp.status_code == 422
    assert "不足" in resp.json()["detail"]


def test_pipeline_skills_merge(client, db_session):
    t = RecordingTranscript(
        title="Merge Test",
        filename="merge.txt",
        file_size=100,
        mime_type="text/plain",
        raw_text="候选人自我介绍时要准备两个版本，让面试官快速了解核心优势。",
        status=ProcessingStatus.PENDING,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    # Pre-create an existing skill that will be the merge target (same transcript)
    existing = SkillEntry(
        transcript_id=t.id,
        perspective=Perspective.CANDIDATE,
        scenario="自我介绍",
        action="准备1分钟版本和3分钟版本",
        expected_result="给面试官留下清晰印象",
        generalized=True,
    )
    db_session.add(existing)
    db_session.commit()
    db_session.refresh(existing)

    mock_skills = {
        "skills": [
            {
                "perspective": "candidate",
                "scenario": "面试自我介绍",
                "action": "准备精简和详细两个版本",
                "expected_result": "让面试官快速了解核心优势",
            }
        ]
    }

    with patch("app.services.pipeline_skills.chat_completion_json", new_callable=AsyncMock) as mock_llm, \
         patch("app.services.pipeline_skills.store_skill_embedding", new_callable=AsyncMock), \
         patch("app.services.pipeline_skills.find_similar_skill_entries", new_callable=AsyncMock, return_value=[existing.id]):
        mock_llm.return_value = mock_skills
        resp = client.post("/api/v1/pipeline/skills", json={"transcript_id": str(t.id)})

    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["merged_count"] == 1
    assert len(body["data"]["skills"]) == 1  # only the merged skill remains

    # Verify the existing skill was updated with merged content
    db_session.refresh(existing)
    assert "自我介绍" in existing.scenario
    # metadata_json should track the merge
    assert "merged_from" in existing.metadata_json


def test_pipeline_course_success(client, db_session):
    # Seed enough content fragments
    t = RecordingTranscript(
        title="Course Base",
        filename="course.txt",
        file_size=100,
        mime_type="text/plain",
        raw_text="x" * 60000,
        word_count=60000,
        status=ProcessingStatus.COMPLETED,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    for i in range(20):
        frag = ContentFragment(
            transcript_id=t.id,
            fragment_type="insight",
            category="面试",
            content=f"面试技巧 {i}: 要自信",
            score=4.0,
        )
        db_session.add(frag)
    db_session.commit()

    mock_outline = {
        "title": "应届生求职课",
        "description": "系统化的求职培训",
        "lessons": [
            {"lesson_number": 1, "title": "简历撰写", "outline": "如何写出好简历"},
            {"lesson_number": 2, "title": "面试准备", "outline": "常见面试题"},
            {"lesson_number": 3, "title": "薪资谈判", "outline": "如何谈薪资"},
        ],
        "conflicts": [],
    }
    mock_lesson = {"content": "讲义内容..."}

    with patch("app.services.pipeline_course.chat_completion_json", new_callable=AsyncMock) as mock_llm:
        mock_llm.side_effect = [mock_outline, mock_lesson, mock_lesson, mock_lesson]
        resp = client.post("/api/v1/pipeline/course", json={"topic_tag": "面试"})

    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["title"] == "应届生求职课"
