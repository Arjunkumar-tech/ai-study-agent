from flask import Blueprint, jsonify
from flask_login import login_required, current_user

from app.practice_models import PracticeAttempt

bp = Blueprint("practice_insights", __name__)


def get_student_performance():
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

    summary = {
        "tests_completed": len(attempts),
        "questions_answered": total_questions,
        "correct_answers": total_correct,
        "overall_accuracy": round(
            total_correct / total_questions * 100, 2
        ) if total_questions else 0
    }

    return attempts, summary, performance, revision_items


@bp.get("/api/practice/insights")
@login_required
def practice_insights():
    attempts, summary, performance, revision_items = (
        get_student_performance()
    )

    return jsonify(
        summary=summary,
        topics=performance,
        weak_topics=[
            item for item in performance if item["weak"]
        ],
        revision_items=revision_items
    )


@bp.get("/api/practice/recommendations")
@login_required
def practice_recommendations():
    attempts, summary, performance, revision_items = (
        get_student_performance()
    )

    overall_accuracy = summary["overall_accuracy"]
    questions_answered = summary["questions_answered"]

    weak_topics = [
        item for item in performance if item["weak"]
    ]

    developing_topics = [
        item for item in performance
        if (
            item["questions_answered"] >= 3
            and 70 <= item["accuracy"] < 85
        )
    ]

    if questions_answered == 0:
        daily_target = 5
        level = "beginner"
        message = (
            "Start with one small practice test every day. "
            "Your recommendations will improve as you complete tests."
        )
    elif overall_accuracy < 50:
        daily_target = 10
        level = "foundation"
        message = (
            "Focus on understanding basic concepts before attempting "
            "difficult questions."
        )
    elif overall_accuracy < 70:
        daily_target = 8
        level = "improving"
        message = (
            "Revise your weak topics and practise easy and medium questions."
        )
    elif overall_accuracy < 85:
        daily_target = 5
        level = "good"
        message = (
            "Your progress is good. Strengthen weaker areas and practise "
            "mixed-difficulty questions."
        )
    else:
        daily_target = 5
        level = "advanced"
        message = (
            "Keep your accuracy high with mixed and challenging practice."
        )

    recommendations = []

    if not performance:
        recommendations.append({
            "type": "start",
            "title": "Start your first practice test",
            "description": (
                "Choose a subject and topic, then complete a 5-question "
                "practice test to begin tracking your progress."
            )
        })

    for item in weak_topics[:5]:
        recommendations.append({
            "type": "weak_topic",
            "subject": item["subject"],
            "topic": item["topic"],
            "title": f"Revise {item['topic']}",
            "description": (
                f"Your accuracy is {item['accuracy']}%. "
                "Revise the concepts, then practise easy questions first."
            ),
            "accuracy": item["accuracy"],
            "suggested_difficulty": "easy"
        })

    for item in developing_topics[:3]:
        recommendations.append({
            "type": "improve",
            "subject": item["subject"],
            "topic": item["topic"],
            "title": f"Improve {item['topic']}",
            "description": (
                f"Your accuracy is {item['accuracy']}%. "
                "Practise medium questions and review every mistake."
            ),
            "accuracy": item["accuracy"],
            "suggested_difficulty": "medium"
        })

    if performance and not weak_topics and not developing_topics:
        recommendations.append({
            "type": "maintain",
            "title": "Maintain your performance",
            "description": (
                "Your measured topics are performing well. "
                "Try mixed and hard questions to strengthen understanding."
            )
        })

    focus_topics = weak_topics[:3] or developing_topics[:3]

    if not focus_topics:
        focus_topics = performance[:3]

    study_plan = []

    plan_steps = [
        {
            "day": 1,
            "title": "Concept revision",
            "difficulty": "easy",
            "instruction": "Revise definitions, formulas and basic concepts."
        },
        {
            "day": 2,
            "title": "Easy practice",
            "difficulty": "easy",
            "instruction": "Solve basic questions and read every explanation."
        },
        {
            "day": 3,
            "title": "Build understanding",
            "difficulty": "medium",
            "instruction": "Practise medium questions from your focus topics."
        },
        {
            "day": 4,
            "title": "Mistake correction",
            "difficulty": "medium",
            "instruction": "Review incorrect answers and solve similar questions."
        },
        {
            "day": 5,
            "title": "Challenge practice",
            "difficulty": "hard",
            "instruction": "Attempt challenging questions after revising concepts."
        },
        {
            "day": 6,
            "title": "Mixed practice test",
            "difficulty": "mixed",
            "instruction": "Attempt a mixed test covering your focus topics."
        },
        {
            "day": 7,
            "title": "Progress review",
            "difficulty": "mixed",
            "instruction": "Retake a test and compare your accuracy with earlier attempts."
        }
    ]

    for step in plan_steps:
        study_plan.append({
            **step,
            "question_target": daily_target,
            "focus_topics": [
                {
                    "subject": item["subject"],
                    "topic": item["topic"]
                }
                for item in focus_topics
            ]
        })

    return jsonify(
        summary=summary,
        level=level,
        message=message,
        daily_question_target=daily_target,
        weak_topics=weak_topics,
        developing_topics=developing_topics,
        recommendations=recommendations,
        study_plan=study_plan,
        progress={
            "topics_tracked": len(performance),
            "weak_topics_count": len(weak_topics),
            "developing_topics_count": len(developing_topics),
            "overall_accuracy": overall_accuracy
        }
    )
    
