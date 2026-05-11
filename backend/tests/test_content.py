from app.models import (
    RecordingTranscript, SocialMediaContent, SkillEntry,
    CourseModule, CourseLesson, ProcessingStatus, Perspective
)


def test_list_social_media(client, db_session):
    t = RecordingTranscript(
        title="SM Base",
        filename="sm.txt",
        file_size=10,
        mime_type="text/plain",
        raw_text="raw",
        status=ProcessingStatus.COMPLETED,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    sm = SocialMediaContent(
        transcript_id=t.id,
        title="小红书标题",
        body="正文内容",
        tags=["标签1"],
        score=4.0,
    )
    db_session.add(sm)
    db_session.commit()

    resp = client.get("/api/v1/social-media")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["total"] >= 1


def test_list_skills(client, db_session):
    t = RecordingTranscript(
        title="Skill Base",
        filename="skill.txt",
        file_size=10,
        mime_type="text/plain",
        raw_text="raw",
        status=ProcessingStatus.COMPLETED,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    sk = SkillEntry(
        transcript_id=t.id,
        perspective=Perspective.CANDIDATE,
        scenario="面试场景",
        action="准备项目介绍",
        expected_result="流畅表达项目价值",
    )
    db_session.add(sk)
    db_session.commit()

    resp = client.get("/api/v1/skills?perspective=candidate")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert len(body["data"]["items"]) >= 1


def test_list_courses(client, db_session):
    course = CourseModule(
        title="求职课",
        description="应届生求职",
        total_lessons=2,
        status=ProcessingStatus.COMPLETED,
    )
    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    lesson1 = CourseLesson(
        course_id=course.id,
        lesson_number=1,
        title="简历",
        outline="简历大纲",
        content="讲义",
    )
    lesson2 = CourseLesson(
        course_id=course.id,
        lesson_number=2,
        title="面试",
        outline="面试大纲",
        content="讲义",
    )
    db_session.add_all([lesson1, lesson2])
    db_session.commit()

    resp = client.get("/api/v1/courses")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["total"] >= 1


def test_get_course_detail(client, db_session):
    course = CourseModule(
        title="Detail Course",
        total_lessons=1,
        status=ProcessingStatus.COMPLETED,
    )
    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    lesson = CourseLesson(
        course_id=course.id,
        lesson_number=1,
        title="L1",
        outline="Outline",
        content="Content",
    )
    db_session.add(lesson)
    db_session.commit()

    resp = client.get(f"/api/v1/courses/{course.id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["title"] == "Detail Course"
    assert len(body["data"]["lessons"]) == 1


def test_get_course_not_found(client):
    resp = client.get("/api/v1/content/courses/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404
