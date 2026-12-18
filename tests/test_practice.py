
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
            "explanation": f"{index + 2} + 2 = {index + 4}.",
            "difficulty": "easy"
        })

    return questions


def configure_ai(app):
    app.config.update(
        AI_API_KEY="test-key",
        AI_MODEL="test-model",
        AI_BASE_URL="https://example.test/v1",
        AI_DAILY_LIMIT=30
    )


def mock_ai(monkeypatch, approved=True):
    import app.practice

    def fake_call_ai(prompt, system_message=None):
        if (
            system_message
            and "independent academic reviewer" in system_message.lower()
        ):
            if approved:
                return {
                    "approved": True,
                    "issues": []
                }

            return {
                "approved": False,
                "issues": [
                    {
                        "question_number": 4,
                        "reason": "The supplied answer is incorrect."
                    }
                ]
            }

        return {
            "title": "Basic Mathematics Test",
            "questions": sample_questions()
        }

    monkeypatch.setattr(
        app.practice,
        "call_ai",
        fake_call_ai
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


def test_generate_and_submit_practice_test(
    client, app, monkeypatch
):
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

    # Performance Insights verification
    insights = client.get("/api/practice/insights")

    assert insights.status_code == 200
    assert insights.json["summary"]["tests_completed"] == 1
    assert insights.json["summary"]["questions_answered"] == 5
    assert insights.json["summary"]["correct_answers"] == 5
    assert insights.json["summary"]["overall_accuracy"] == 100

    assert len(insights.json["topics"]) == 1
    assert insights.json["topics"][0]["accuracy"] == 100
    assert insights.json["topics"][0]["weak"] is False
    assert insights.json["weak_topics"] == []
    assert insights.json["revision_items"] == []


def test_academic_review_rejects_invalid_test(
    client, app, monkeypatch
):
    configure_ai(app)
    mock_ai(monkeypatch, approved=False)

    register_student(client, "practicereject@example.com")

    response = generate_test(client)

    assert response.status_code == 502
    assert "academically valid test" in response.json["error"]

    tests = client.get("/api/practice/tests")

    assert tests.status_code == 200
    assert tests.json["tests"] == []


def test_duplicate_options_are_rejected():
    from app.practice import validate_questions

    questions = sample_questions()
    questions[0]["options"]["D"] = questions[0]["options"]["A"]

    data = {
        "title": "Invalid Test",
        "questions": questions
    }

    try:
        validate_questions(data, 5)
        assert False, "Duplicate options should be rejected."
    except ValueError as exc:
        assert "Duplicate answer options" in str(exc)


def test_duplicate_questions_are_rejected():
    from app.practice import validate_questions

    questions = sample_questions()
    questions[1]["question"] = questions[0]["question"]

    data = {
        "title": "Duplicate Test",
        "questions": questions
    }

    try:
        validate_questions(data, 5)
        assert False, "Duplicate questions should be rejected."
    except ValueError as exc:
        assert "Duplicate questions" in str(exc)


def test_practice_test_student_data_isolation(
    client, app, monkeypatch
):
    configure_ai(app)
    mock_ai(monkeypatch)

    register_student(client, "practiceowner@example.com")

    response = generate_test(client)
    assert response.status_code == 201

    test_id = response.json["test"]["id"]

    # Submit an attempt for the first student.
    result = client.post(
        f"/api/practice/tests/{test_id}/submit",
        json={"answers": {str(i): "B" for i in range(5)}}
    )
    assert result.status_code == 201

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

    # Other student must not see the first student's insights.
    insights = client.get("/api/practice/insights")

    assert insights.status_code == 200
    assert insights.json["summary"]["tests_completed"] == 0
    assert insights.json["summary"]["questions_answered"] == 0
    assert insights.json["topics"] == []
    assert insights.json["weak_topics"] == []
    assert insights.json["revision_items"] == []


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
    assert client.get("/api/practice/tests").status_code == 401
    assert client.get("/api/practice/insights").status_code == 401


def test_recommendations_for_new_student(client):
    register_student(client, "recommendnew@example.com")

    response = client.get("/api/practice/recommendations")

    assert response.status_code == 200
    data = response.json

    assert data["level"] == "beginner"
    assert data["daily_question_target"] == 5
    assert data["summary"]["questions_answered"] == 0
    assert len(data["study_plan"]) == 7
    assert data["recommendations"][0]["type"] == "start"


def test_recommendations_detect_weak_topics(
    client, app, monkeypatch
):
    configure_ai(app)
    mock_ai(monkeypatch)

    register_student(client, "recommendweak@example.com")

    response = generate_test(client)
    assert response.status_code == 201

    test_id = response.json["test"]["id"]

    # 2 correct and 3 incorrect answers: 40% accuracy.
    answers = {
        "0": "B",
        "1": "B",
        "2": "A",
        "3": "A",
        "4": "A"
    }

    for _ in range(2):
        result = client.post(
            f"/api/practice/tests/{test_id}/submit",
            json={"answers": answers}
        )
        assert result.status_code == 201

    response = client.get("/api/practice/recommendations")

    assert response.status_code == 200
    data = response.json

    assert data["level"] == "foundation"
    assert data["daily_question_target"] == 10

    assert len(data["weak_topics"]) == 1
    assert data["weak_topics"][0]["accuracy"] == 40

    assert data["progress"]["weak_topics_count"] == 1
    assert len(data["study_plan"]) == 7

    assert any(
        item["type"] == "weak_topic"
        for item in data["recommendations"]
    )


def test_recommendations_require_login(client):
    response = client.get("/api/practice/recommendations")
    assert response.status_code == 401
    
def test_student_performance_analyzer_for_new_student(client):
    register_student(client, "analyzernew@example.com")

    response = client.get("/api/practice/analyzer")

    assert response.status_code == 200

    data = response.json

    assert data["summary"]["tests_completed"] == 0
    assert data["summary"]["questions_answered"] == 0
    assert data["summary"]["overall_accuracy"] == 0
    assert data["summary"]["performance_level"] == "not_started"

    assert data["subjects"] == []
    assert data["topics"] == []
    assert data["strong_topics"] == []
    assert data["weak_topics"] == []


def test_student_performance_analyzer_calculates_accuracy(
    client, app, monkeypatch
):
    configure_ai(app)
    mock_ai(monkeypatch)

    register_student(client, "analyzercalc@example.com")

    response = generate_test(client)
    assert response.status_code == 201

    test_id = response.json["test"]["id"]

    result = client.post(
        f"/api/practice/tests/{test_id}/submit",
        json={
            "answers": {
                "0": "B",
                "1": "B",
                "2": "A",
                "3": "A",
                "4": "A"
            }
        }
    )

    assert result.status_code == 201

    response = client.get("/api/practice/analyzer")

    assert response.status_code == 200

    data = response.json

    assert data["summary"]["tests_completed"] == 1
    assert data["summary"]["questions_answered"] == 5
    assert data["summary"]["correct_answers"] == 2
    assert data["summary"]["wrong_answers"] == 3
    assert data["summary"]["overall_accuracy"] == 40

    assert data["summary"]["performance_level"] == "foundation"

    assert len(data["subjects"]) == 1
    assert data["subjects"][0]["subject"] == "Mathematics"
    assert data["subjects"][0]["accuracy"] == 40

    assert len(data["weak_topics"]) == 1
    assert data["weak_topics"][0]["topic"] == "Basic Addition"

    assert len(data["mistake_analysis"]["recent_mistakes"]) == 3


def test_student_performance_analyzer_requires_login(client):
    response = client.get("/api/practice/analyzer")
    assert response.status_code == 401


def test_student_performance_analyzer_data_isolation(
    client, app, monkeypatch
):
    configure_ai(app)
    mock_ai(monkeypatch)

    register_student(client, "analyzerowner@example.com")

    response = generate_test(client)
    assert response.status_code == 201

    test_id = response.json["test"]["id"]

    result = client.post(
        f"/api/practice/tests/{test_id}/submit",
        json={"answers": {str(i): "B" for i in range(5)}}
    )
    assert result.status_code == 201

    client.post("/api/auth/logout")

    register_student(client, "analyzerother@example.com")

    response = client.get("/api/practice/analyzer")

    assert response.status_code == 200
    assert response.json["summary"]["tests_completed"] == 0
    assert response.json["subjects"] == []
    assert response.json["topics"] == []
    assert response.json["strong_topics"] == []
    assert response.json["weak_topics"] == []
    
    
