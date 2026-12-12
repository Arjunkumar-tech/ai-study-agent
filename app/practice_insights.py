from flask import Blueprint, jsonify
from flask_login import login_required, current_user

from app.practice_models import PracticeAttempt

bp = Blueprint("practice_insights", __name__)


@bp.get("/api/practice/insights")
@login_required
def practice_insights():
    attempts = (
        PracticeAttempt.query
        .filter_by(student_id=current_user.id)
        .order_by(PracticeAttempt.id.desc())
        .limit(100)
        .all()
    )

    topics = {}
    revision_items = []
    total_questions = 0
    total_correct = 0

    for attempt in attempts:
        test = attempt.practice_test

        if not test:
            continue

        key = (
            str(test.subject).strip().casefold(),
            str(test.topic).strip().casefold()
        )

        if key not in topics:
            topics[key] = {
                "subject": test.subject,
                "topic": test.topic,
                "attempts": 0,
                "questions_answered": 0,
                "correct_answers": 0
            }

        topic_data = topics[key]
        topic_data["attempts"] += 1

        for item in (attempt.feedback or []):
            if not isinstance(item, dict):
                continue

            topic_data["questions_answered"] += 1
            total_questions += 1

            if item.get("is_correct") is True:
                topic_data["correct_answers"] += 1
                total_correct += 1

            elif len(revision_items) < 10:
                revision_items.append({
                    "subject": test.subject,
                    "topic": test.topic,
                    "question": item.get("question", ""),
                    "correct_answer": item.get("correct_answer", ""),
                    "explanation": item.get("explanation", "")
                })

    performance = []

    for item in topics.values():
        answered = item["questions_answered"]

        accuracy = round(
            item["correct_answers"] / answered * 100, 2
        ) if answered else 0

        performance.append({
            **item,
            "accuracy": accuracy,
            "weak": answered >= 3 and accuracy < 70
        })

    performance.sort(
        key=lambda item: (
            item["accuracy"],
            -item["questions_answered"]
        )
    )

    return jsonify(
        summary={
            "tests_completed": len(attempts),
            "questions_answered": total_questions,
            "correct_answers": total_correct,
            "overall_accuracy": round(
                total_correct / total_questions * 100, 2
            ) if total_questions else 0
        },
        topics=performance,
        weak_topics=[
            item for item in performance if item["weak"]
        ],
        revision_items=revision_items
  )
  
