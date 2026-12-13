
from datetime import date, datetime, timedelta, timezone

from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user

from app import db
from app.planner_models import StudyGoal, StudyTask

bp = Blueprint("planner", __name__)


def today_utc():
    return datetime.now(timezone.utc).date()


def parse_date(value):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def task_to_dict(task):
    return {
        "id": task.id,
        "title": task.title,
        "subject": task.subject,
        "topic": task.topic,
        "task_date": task.task_date.isoformat(),
        "duration_minutes": task.duration_minutes,
        "difficulty": task.difficulty,
        "completed": task.completed,
        "completed_at": (
            task.completed_at.isoformat()
            if task.completed_at else None
        )
    }


def get_or_create_goal():
    goal = StudyGoal.query.filter_by(
        student_id=current_user.id
    ).first()

    if not goal:
        goal = StudyGoal(student_id=current_user.id)
        db.session.add(goal)
        db.session.commit()

    return goal


def goal_to_dict(goal):
    return {
        "daily_target_minutes": goal.daily_target_minutes,
        "weekly_target_days": goal.weekly_target_days
    }


@bp.route("/api/planner/goals", methods=["GET", "PUT"])
@login_required
def planner_goals():
    if request.method == "GET":
        goal = get_or_create_goal()
        return jsonify(goal=goal_to_dict(goal))

    data = request.get_json(silent=True) or {}

    daily_minutes = data.get("daily_target_minutes", 60)
    weekly_days = data.get("weekly_target_days", 5)

    if (
        isinstance(daily_minutes, bool)
        or not isinstance(daily_minutes, int)
        or not 15 <= daily_minutes <= 600
    ):
        return jsonify(error="Daily target must be 15–600 minutes."), 400

    if (
        isinstance(weekly_days, bool)
        or not isinstance(weekly_days, int)
        or not 1 <= weekly_days <= 7
    ):
        return jsonify(error="Weekly target must be 1–7 days."), 400

    goal = get_or_create_goal()
    goal.daily_target_minutes = daily_minutes
    goal.weekly_target_days = weekly_days

    db.session.commit()

    return jsonify(
        message="Study goals updated.",
        goal=goal_to_dict(goal)
    )


@bp.route("/api/planner/tasks", methods=["GET", "POST"])
@login_required
def planner_tasks():
    if request.method == "GET":
        selected_date = request.args.get("date")

        query = StudyTask.query.filter_by(
            student_id=current_user.id
        )

        if selected_date:
            parsed = parse_date(selected_date)
            if not parsed:
                return jsonify(error="Invalid date. Use YYYY-MM-DD."), 400
            query = query.filter_by(task_date=parsed)

        tasks = query.order_by(
            StudyTask.task_date.asc(),
            StudyTask.id.asc()
        ).limit(200).all()

        return jsonify(tasks=[task_to_dict(task) for task in tasks])

    data = request.get_json(silent=True) or {}

    title = str(data.get("title", "")).strip()
    subject = str(data.get("subject", "")).strip()
    topic = str(data.get("topic", "")).strip()
    task_date = parse_date(data.get("task_date"))
    duration = data.get("duration_minutes", 30)
    difficulty = str(data.get("difficulty", "medium")).lower()

    if not title or len(title) > 160:
        return jsonify(error="Title is required (maximum 160 characters)."), 400

    if not subject or len(subject) > 100:
        return jsonify(error="Subject is required (maximum 100 characters)."), 400

    if len(topic) > 180:
        return jsonify(error="Topic must be 180 characters or fewer."), 400

    if not task_date:
        return jsonify(error="A valid task_date is required (YYYY-MM-DD)."), 400

    if task_date < today_utc() - timedelta(days=30):
        return jsonify(error="Tasks cannot be created more than 30 days in the past."), 400

    if task_date > today_utc() + timedelta(days=365):
        return jsonify(error="Task date is too far in the future."), 400

    if (
        isinstance(duration, bool)
        or not isinstance(duration, int)
        or not 5 <= duration <= 600
    ):
        return jsonify(error="Duration must be between 5 and 600 minutes."), 400

    if difficulty not in {"easy", "medium", "hard"}:
        return jsonify(error="Difficulty must be easy, medium, or hard."), 400

    task = StudyTask(
        student_id=current_user.id,
        title=title,
        subject=subject,
        topic=topic,
        task_date=task_date,
        duration_minutes=duration,
        difficulty=difficulty
    )

    db.session.add(task)
    db.session.commit()

    return jsonify(
        message="Study task created.",
        task=task_to_dict(task)
    ), 201


@bp.route("/api/planner/tasks/<int:task_id>", methods=["PATCH", "DELETE"])
@login_required
def planner_task_detail(task_id):
    task = StudyTask.query.filter_by(
        id=task_id,
        student_id=current_user.id
    ).first()

    if not task:
        return jsonify(error="Task not found."), 404

    if request.method == "DELETE":
        db.session.delete(task)
        db.session.commit()
        return jsonify(message="Study task deleted.")

    data = request.get_json(silent=True) or {}

    if "completed" in data:
        completed = data["completed"]

        if not isinstance(completed, bool):
            return jsonify(error="completed must be true or false."), 400

        task.completed = completed
        task.completed_at = (
            datetime.now(timezone.utc) if completed else None
        )

    if "title" in data:
        title = str(data["title"]).strip()
        if not title or len(title) > 160:
            return jsonify(error="Invalid title."), 400
        task.title = title

    if "subject" in data:
        subject = str(data["subject"]).strip()
        if not subject or len(subject) > 100:
            return jsonify(error="Invalid subject."), 400
        task.subject = subject

    if "topic" in data:
        topic = str(data["topic"]).strip()
        if len(topic) > 180:
            return jsonify(error="Topic is too long."), 400
        task.topic = topic

    if "task_date" in data:
        parsed = parse_date(data["task_date"])
        if not parsed:
            return jsonify(error="Invalid task date."), 400
        task.task_date = parsed

    if "duration_minutes" in data:
        duration = data["duration_minutes"]
        if (
            isinstance(duration, bool)
            or not isinstance(duration, int)
            or not 5 <= duration <= 600
        ):
            return jsonify(error="Invalid duration."), 400
        task.duration_minutes = duration

    if "difficulty" in data:
        difficulty = str(data["difficulty"]).lower()
        if difficulty not in {"easy", "medium", "hard"}:
            return jsonify(error="Invalid difficulty."), 400
        task.difficulty = difficulty

    db.session.commit()

    return jsonify(
        message="Study task updated.",
        task=task_to_dict(task)
    )


@bp.get("/api/planner/overview")
@login_required
def planner_overview():
    today = today_utc()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    goal = get_or_create_goal()

    today_tasks = StudyTask.query.filter_by(
        student_id=current_user.id,
        task_date=today
    ).order_by(StudyTask.id.asc()).all()

    week_tasks = StudyTask.query.filter(
        StudyTask.student_id == current_user.id,
        StudyTask.task_date >= week_start,
        StudyTask.task_date <= week_end
    ).all()

    completed_today = [
        task for task in today_tasks if task.completed
    ]

    completed_week = [
        task for task in week_tasks if task.completed
    ]

    completed_minutes_today = sum(
        task.duration_minutes for task in completed_today
    )

    completed_days = {
        task.task_date
        for task in StudyTask.query.filter_by(
            student_id=current_user.id,
            completed=True
        ).all()
    }

    streak = 0
    cursor = today if today in completed_days else today - timedelta(days=1)

    while cursor in completed_days:
        streak += 1
        cursor -= timedelta(days=1)

    return jsonify(
        date=today.isoformat(),
        goal=goal_to_dict(goal),
        today={
            "total_tasks": len(today_tasks),
            "completed_tasks": len(completed_today),
            "planned_minutes": sum(
                task.duration_minutes for task in today_tasks
            ),
            "completed_minutes": completed_minutes_today,
            "target_minutes": goal.daily_target_minutes,
            "target_reached": (
                completed_minutes_today >= goal.daily_target_minutes
            ),
            "tasks": [task_to_dict(task) for task in today_tasks]
        },
        week={
            "start": week_start.isoformat(),
            "end": week_end.isoformat(),
            "total_tasks": len(week_tasks),
            "completed_tasks": len(completed_week),
            "completed_days": len({
                task.task_date for task in completed_week
            }),
            "target_days": goal.weekly_target_days,
            "completed_minutes": sum(
                task.duration_minutes for task in completed_week
            )
        },
        streak_days=streak
      )
          
