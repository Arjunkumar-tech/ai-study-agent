import json


def register_student(client, email):
    response = client.post(
        "/api/auth/register",
        json={
            "display_name": "Practice Student",
            "email": email,
            "password": "long-password-123"
        }
    )
    assert response.status_code == 201

    profile = client.put(
        "/api/student/profile",
        json={
            "board": None,
            "class_level": 10,
            "stream": None,
            "academic_session": "2026-27",
            "language": "en",
            "subjects": ["Mathematics", "Science"]
        }
    )
    assert profile.status_code == 200


def sample_questions():
    questions = []

    for index in range(5):
        questions.append({
            "question": f"What is {index + 2} + 2?",
            "options": {
                "A": str(index + 3),
                "B": str(index + 4),
                "C": str(index + 5),
                "D": str(index + 6)
            },
            "correct_answer": "B",
            "explanation": "Add the two numbers to get the answer.",
            "difficulty": "easy"
        })

    return questions


class FakeAIResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "title": "Basic Mathematics Test",
                        "questions": sample_questions()
                    })
                }
            }]
        }


def configure_ai(app):
    app.config.update(
        AI_API_KEY="test-key",
        AI_MODEL="test-model",
        AI_BASE_URL="https://example.test/v1",
        AI_DAILY_LIMIT=30
    )


def mock_ai(monkeypatch):
    import app.practice

    monkeypatch.setattr(
        app.practice.requests,
        "post",
        lambda *args, **kwargs: FakeAIResponse()
    )


def generate_test(client):
    return client.post(
        "/api/practice/generate",
        json={
            "subject": "Mathematics",
            "topic": "Basic Addition",
            "difficulty": "easy",
            "language": "en",
            "count": 5
        }
    )


def test_generate_and_submit_practice_test(client, app, monkeypatch):
    configure_ai(app)
    mock_ai(monkeypatch)

    register_student(client, "practice1@example.com")

    response = generate_test(client)

    assert response.status_code == 201

    test_id = response.json["test"]["id"]
    questions = response.json["test"]["questions"]

    assert len(questions) == 5
    assert "correct_answer" not in questions[0]

    detail = client.get(f"/api/practice/tests/{test_id}")
    assert detail.status_code == 200

    answers = {str(i): "B" for i in range(5)}

    result = client.post(
        f"/api/practice/tests/{test_id}/submit",
        json={"answers": answers}
    )

    assert result.status_code == 201
    assert result.json["result"]["score"] == 5
    assert result.json["result"]["percentage"] == 100

    attempts = client.get("/api/practice/attempts")
    assert attempts.status_code == 200
    assert len(attempts.json["attempts"]) == 1


def test_practice_test_student_data_isolation(
    client, app, monkeypatch
):
    configure_ai(app)
    mock_ai(monkeypatch)

    register_student(client, "practiceowner@example.com")

    response = generate_test(client)
    assert response.status_code == 201

    test_id = response.json["test"]["id"]

    assert client.post("/api/auth/logout").status_code == 200

    register_student(client, "practiceother@example.com")

    assert client.get(
        f"/api/practice/tests/{test_id}"
    ).status_code == 404

    assert client.post(
        f"/api/practice/tests/{test_id}/submit",
        json={"answers": {"0": "B"}}
    ).status_code == 404

    assert client.get(
        "/api/practice/attempts"
    ).json["attempts"] == []


def test_practice_generation_rejects_invalid_count(client):
    register_student(client, "practiceinvalid@example.com")

    response = client.post(
        "/api/practice/generate",
        json={
            "subject": "Mathematics",
            "topic": "Addition",
            "count": 50
        }
    )

    assert response.status_code == 400


def test_practice_api_requires_login(client):
    response = client.get("/api/practice/tests")
    assert response.status_code == 401
  
