import io
from app.models import RecordingTranscript, ProcessingStatus


def test_create_transcript_txt(client):
    data = {"title": "Test Transcript"}
    files = {"file": ("test.txt", io.BytesIO(b"Hello world, this is a test transcript."), "text/plain")}
    resp = client.post("/api/v1/transcripts", data=data, files=files)
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["title"] == "Test Transcript"
    assert body["data"]["status"] == "pending"


def test_create_transcript_empty_file(client):
    data = {"title": "Empty"}
    files = {"file": ("empty.txt", io.BytesIO(b""), "text/plain")}
    resp = client.post("/api/v1/transcripts", data=data, files=files)
    assert resp.status_code == 422


def test_list_transcripts(client):
    # Create a transcript first
    data = {"title": "List Test"}
    files = {"file": ("list.txt", io.BytesIO(b"Some content here."), "text/plain")}
    client.post("/api/v1/transcripts", data=data, files=files)

    resp = client.get("/api/v1/transcripts")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["total"] >= 1


def test_get_transcript(client, db_session):
    t = RecordingTranscript(
        title="Get Me",
        filename="get.txt",
        file_size=10,
        mime_type="text/plain",
        raw_text="raw",
        status=ProcessingStatus.PENDING,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    resp = client.get(f"/api/v1/transcripts/{t.id}")
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "Get Me"


def test_get_transcript_not_found(client):
    resp = client.get("/api/v1/transcripts/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


def test_update_transcript(client, db_session):
    t = RecordingTranscript(
        title="Old Title",
        filename="old.txt",
        file_size=10,
        mime_type="text/plain",
        raw_text="raw",
        status=ProcessingStatus.PENDING,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    resp = client.patch(f"/api/v1/transcripts/{t.id}", json={"title": "New Title"})
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "New Title"


def test_delete_transcript(client, db_session):
    t = RecordingTranscript(
        title="Delete Me",
        filename="del.txt",
        file_size=10,
        mime_type="text/plain",
        raw_text="raw",
        status=ProcessingStatus.PENDING,
    )
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)

    resp = client.delete(f"/api/v1/transcripts/{t.id}")
    assert resp.status_code == 200
    assert resp.json()["data"]["deleted"] is True
