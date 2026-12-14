
from datetime import date, timedelta


def register_student(client, email):
    response = client.post(
        "/api/auth/register",
        json={
            "display_name": "Planner Student",
            "email": email,
            "password": "long-password-123"
        }
    )
    assert response.status_code == 201


def create_task(client, **overrides):
    data = {
        "title": "Revise Mathematics",
        "subject": "Mathematics",
        "topic": "Quadratic Equations",
        "task_date": date.today().isoformat(),
        "duration_minutes": 30,
        "difficulty": "medium"
    }
    data.update(overrides)

    return client.post("/api/planner/tasks", json=data)


def test_planner_default_goals(client):
    register_student(client, "plannergoals@example.com")

    response = client.get("/api/planner/goals")

    assert response.status_code == 200
    assert response.json["goal"]["daily_target_minutes"] == 60
    assert response.json["goal"]["weekly_target_days"] == 5


def test_update_planner_goals(client):
    register_student(client, "plannerupdate@example.com")

    response = client.put(
        "/api/planner/goals",
        json={
            "daily_target_minutes": 120,
            "weekly_target_days": 6
        }
    )

    assert response.status_code == 200
    assert response.json["goal"]["daily_target_minutes"] == 120
    assert response.json["goal"]["weekly_target_days"] == 6


def test_planner_rejects_invalid_goals(client):
    register_student(client, "plannerinvalid@example.com")

    response = client.put(
        "/api/planner/goals",
        json={
            "daily_target_minutes": 5,
            "weekly_target_days": 9
        }
    )

    assert response.status_code == 400


def test_create_and_list_study_tasks(client):
    register_student(client, "plannertasks@example.com")

    response = create_task(client)

    assert response.status_code == 201
    task_id = response.json["task"]["id"]

    assert response.json["task"]["title"] == "Revise Mathematics"
    assert response.json["task"]["completed"] is False

    tasks = client.get(
        f"/api/planner/tasks?date={date.today().isoformat()}"
    )

    assert tasks.status_code == 200
    assert len(tasks.json["tasks"]) == 1
    assert tasks.json["tasks"][0]["id"] == task_id


def test_update_and_complete_study_task(client):
    register_student(client, "plannercomplete@example.com")

    response = create_task(client)
    assert response.status_code == 201

    task_id = response.json["task"]["id"]

    updated = client.patch(
        f"/api/planner/tasks/{task_id}",
        json={
            "completed": True,
            "title": "Completed Mathematics Revision"
        }
    )

    assert updated.status_code == 200
    assert updated.json["task"]["completed"] is True
    assert updated.json["task"]["completed_at"] is not None
    assert updated.json["task"]["title"] == "Completed Mathematics Revision"

    reopened = client.patch(
        f"/api/planner/tasks/{task_id}",
        json={"completed": False}
    )

    assert reopened.status_code == 200
    assert reopened.json["task"]["completed"] is False
    assert reopened.json["task"]["completed_at"] is None


def test_delete_study_task(client):
    register_student(client, "plannerdelete@example.com")

    response = create_task(client)
    task_id = response.json["task"]["id"]

    deleted = client.delete(
        f"/api/planner/tasks/{task_id}"
    )

    assert deleted.status_code == 200

    missing = client.patch(
        f"/api/planner/tasks/{task_id}",
        json={"completed": True}
    )

    assert missing.status_code == 404


def test_planner_rejects_invalid_task_data(client):
    register_student(client, "plannerbadtask@example.com")

    response = create_task(
        client,
        title="",
        duration_minutes=999
    )

    assert response.status_code == 400


def test_planner_rejects_invalid_task_date_filter(client):
    register_student(client, "plannerdate@example.com")

    response = client.get(
        "/api/planner/tasks?date=not-a-date"
    )

    assert response.status_code == 400


def test_planner_overview_tracks_daily_progress(client):
    register_student(client, "planneroverview@example.com")

    client.put(
        "/api/planner/goals",
        json={
            "daily_target_minutes": 60,
            "weekly_target_days": 5
        }
    )

    first = create_task(
        client,
        title="Mathematics",
        duration_minutes=30
    )
    second = create_task(
        client,
        title="Science",
        subject="Science",
        topic="Physics",
        duration_minutes=30
    )

    assert first.status_code == 201
    assert second.status_code == 201

    first_id = first.json["task"]["id"]
    second_id = second.json["task"]["id"]

    client.patch(
        f"/api/planner/tasks/{first_id}",
        json={"completed": True}
    )

    client.patch(
        f"/api/planner/tasks/{second_id}",
        json={"completed": True}
    )

    response = client.get("/api/planner/overview")

    assert response.status_code == 200

    today = response.json["today"]

    assert today["total_tasks"] == 2
    assert today["completed_tasks"] == 2
    assert today["completed_minutes"] == 60
    assert today["target_reached"] is True

    assert response.json["streak_days"] >= 1


def test_planner_student_data_isolation(client):
    register_student(client, "plannerowner@example.com")

    response = create_task(client)
    assert response.status_code == 201

    task_id = response.json["task"]["id"]

    client.put(
        "/api/planner/goals",
        json={
            "daily_target_minutes": 150,
            "weekly_target_days": 7
        }
    )

    assert client.post("/api/auth/logout").status_code == 200

    register_student(client, "plannerother@example.com")

    # Another student cannot view the first student's task.
    assert client.patch(
        f"/api/planner/tasks/{task_id}",
        json={"completed": True}
    ).status_code == 404

    assert client.delete(
        f"/api/planner/tasks/{task_id}"
    ).status_code == 404

    # The second student gets their own default goals.
    goals = client.get("/api/planner/goals")

    assert goals.status_code == 200
    assert goals.json["goal"]["daily_target_minutes"] == 60
    assert goals.json["goal"]["weekly_target_days"] == 5

    tasks = client.get("/api/planner/tasks")
    assert tasks.status_code == 200
    assert tasks.json["tasks"] == []

    overview = client.get("/api/planner/overview")
    assert overview.status_code == 200
    assert overview.json["today"]["total_tasks"] == 0


def test_planner_apis_require_login(client):
    assert client.get("/api/planner/goals").status_code == 401
    assert client.put(
        "/api/planner/goals",
        json={"daily_target_minutes": 60, "weekly_target_days": 5}
    ).status_code == 401

    assert client.get("/api/planner/tasks").status_code == 401
    assert client.post(
        "/api/planner/tasks",
        json={}
    ).status_code == 401

    assert client.get("/api/planner/overview").status_code == 401
  
