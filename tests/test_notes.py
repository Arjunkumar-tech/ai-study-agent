def register_student(client, email):
    return client.post(
        "/api/auth/register",
        json={
            "display_name": "Test Student",
            "email": email,
            "password": "long-password-123"
        }
    )


class FakeAIResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {
            "choices": [
                {
                    "message": {
                        "content": "Photosynthesis is the process by which green plants prepare food using sunlight."
                    }
                }
            ]
        }


def configure_ai(app):
    app.config.update(
        AI_API_KEY="test-key",
        AI_MODEL="test-model",
        AI_BASE_URL="https://example.test/v1",
        AI_DAILY_LIMIT=30
    )


def configure_profile(client):
    return client.put(
        "/api/student/profile",
        json={
            "board": None,
            "class_level": 10,
            "stream": None,
            "academic_session": "2026-27",
            "language": "en",
            "subjects": ["Science", "Mathematics"]
        }
    )


def mock_ai(monkeypatch):
    import app.notes
    monkeypatch.setattr(
        app.notes.requests,
        "post",
        lambda *args, **kwargs: FakeAIResponse()
    )


def test_generate_and_retrieve_notes(client, monkeypatch, app):
    configure_ai(app)
    mock_ai(monkeypatch)

    assert register_student(client, "notes1@example.com").status_code == 201
    assert configure_profile(client).status_code == 200

    response = client.post(
        "/api/notes/generate",
        json={
            "subject": "Biology",
            "topic": "Photosynthesis",
            "note_type": "summary",
            "language": "en"
        }
    )

    assert response.status_code == 201
    note_id = response.json["note"]["id"]

    detail = client.get(f"/api/notes/{note_id}")
    assert detail.status_code == 200
    assert "Photosynthesis" in detail.json["content"]

    listing = client.get("/api/notes")
    assert listing.status_code == 200
    assert len(listing.json["notes"]) == 1


def test_student_cannot_access_another_students_notes(
    client, monkeypatch, app
):
    configure_ai(app)
    mock_ai(monkeypatch)

    assert register_student(client, "owner@example.com").status_code == 201
    assert configure_profile(client).status_code == 200

    response = client.post(
        "/api/notes/generate",
        json={
            "subject": "Biology",
            "topic": "Photosynthesis",
            "note_type": "revision",
            "language": "en"
        }
    )

    assert response.status_code == 201
    note_id = response.json["note"]["id"]

    assert client.post("/api/auth/logout").status_code == 200
    assert register_student(client, "other@example.com").status_code == 201

    assert client.get(f"/api/notes/{note_id}").status_code == 404
    assert client.delete(f"/api/notes/{note_id}").status_code == 404
    assert client.get("/api/notes").json["notes"] == []


def test_invalid_notes_request(client):
    assert register_student(client, "invalid@example.com").status_code == 201
    assert configure_profile(client).status_code == 200

    response = client.post(
        "/api/notes/generate",
        json={
            "subject": "",
            "topic": "Photosynthesis",
            "note_type": "summary"
        }
    )

    assert response.status_code == 400
    
