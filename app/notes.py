
from datetime import date

import requests

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user

from app import db, limiter
from app.models import StudyNote, AIUsage
from app.notes_engine import (
    build_academic_prompt,
    check_note_quality,
    build_review_prompt,
    review_note_quality,
)

bp = Blueprint("notes", __name__)

NOTE_TYPES = ("summary", "revision", "questions", "exam")


def call_ai(base, key, model, messages):
    """Send a request to the configured OpenAI-compatible AI service."""

    response = requests.post(
        base + "/chat/completions",
        json={
            "model": model,
            "messages": messages,
            "temperature": 0.2,
        },
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        timeout=current_app.config["AI_TIMEOUT_SECONDS"],
    )

    response.raise_for_status()

    result = response.json()
    content = result["choices"][0]["message"]["content"]

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Empty AI response")

    return content.strip()


@bp.post("/api/notes/generate")
@login_required
@limiter.limit("10 per hour")
def generate_notes():
    data = request.get_json(silent=True) or {}

    subject = str(data.get("subject", "")).strip()
    topic = str(data.get("topic", "")).strip()
    note_type = str(data.get("note_type", "summary")).strip()
    profile = current_user.profile

    language = str(
        data.get("language")
        or (profile.language if profile else "en")
    )

    if not subject or len(subject) > 100:
        return jsonify(
            error="Enter a valid subject (maximum 100 characters)."
        ), 400

    if not topic or len(topic) > 180:
        return jsonify(
            error="Enter a valid chapter or topic (maximum 180 characters)."
        ), 400

    if note_type not in NOTE_TYPES:
        return jsonify(error="Invalid notes type."), 400

    if language not in ("hi", "en"):
        return jsonify(error="Language must be hi or en."), 400

    if not profile or not profile.class_level:
        return jsonify(
            error="Please complete your academic profile first."
        ), 400

    key = current_app.config.get("AI_API_KEY")
    model = current_app.config.get("AI_MODEL")
    base = current_app.config.get("AI_BASE_URL", "").rstrip("/")

    if not key or not model or not base:
        return jsonify(error="AI service is not configured."), 503

    # Question banks use two AI calls: generation + independent review.
    request_cost = 2 if note_type == "questions" else 1

    try:
        today = date.today()

        usage = (
            AIUsage.query
            .filter_by(
                student_id=current_user.id,
                request_date=today
            )
            .with_for_update()
            .first()
        )

        if not usage:
            usage = AIUsage(
                student_id=current_user.id,
                request_date=today,
                requests=0
            )
            db.session.add(usage)
            db.session.flush()

        if (
            usage.requests + request_cost
            > current_app.config["AI_DAILY_LIMIT"]
        ):
            db.session.rollback()
            return jsonify(
                error="Daily AI usage limit reached. Try again tomorrow."
            ), 429

        prompt = build_academic_prompt(
            profile=profile,
            subject=subject,
            topic=topic,
            note_type=note_type,
            language=language
        )

        content = call_ai(
            base,
            key,
            model,
            [
                {
                    "role": "system",
                    "content": (
                        "You are an expert Indian school teacher "
                        "and patient academic tutor. Teach concepts "
                        "in simple language. Generate accurate, "
                        "complete, topic-specific study material. "
                        "Check calculations and answer consistency. "
                        "Never replace academic content with generic advice."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Independent academic review for important question banks.
        if note_type == "questions":
            review_prompt = build_review_prompt(
    content=content,
    language=language,
    profile=profile,
    subject=subject,
    topic=topic
            )
    
            

            reviewed_content = call_ai(
                base,
                key,
                model,
                [
                    {
                        "role": "system",
                        "content": (
                            "You are an independent academic reviewer. "
                            "Recalculate and verify the complete material. "
                            "Correct errors and return only the clean, "
                            "student-ready version. Preserve every question."
                        )
                    },
                    {
                        "role": "user",
                        "content": review_prompt
                    }
                ]
            )

            content = reviewed_content
            warnings = review_note_quality(content, note_type)

        else:
            warnings = check_note_quality(content, note_type)

        note = StudyNote(
            student_id=current_user.id,
            title=f"{topic} - {note_type.title()}"[:180],
            subject=subject,
            topic=topic,
            note_type=note_type,
            language=language,
            content=content
        )

        db.session.add(note)
        usage.requests += request_cost
        db.session.commit()

        return jsonify(
            message="Study notes generated successfully.",
            note={
                "id": note.id,
                "title": note.title,
                "subject": note.subject,
                "topic": note.topic,
                "note_type": note.note_type,
                "language": note.language,
                "content": note.content
            },
            quality_warnings=warnings
        ), 201

    except (
        requests.RequestException,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        AttributeError
    ):
        db.session.rollback()
        current_app.logger.exception(
            "AI notes generation failed"
        )
        return jsonify(
            error="AI service is temporarily unavailable. Please try again."
        ), 502


@bp.get("/api/notes")
@login_required
def list_notes():
    notes = (
        StudyNote.query
        .filter_by(student_id=current_user.id)
        .order_by(StudyNote.id.desc())
        .limit(50)
        .all()
    )

    return jsonify(notes=[
        {
            "id": note.id,
            "title": note.title,
            "subject": note.subject,
            "topic": note.topic,
            "note_type": note.note_type,
            "created_at": note.created_at.isoformat()
        }
        for note in notes
    ])


@bp.get("/api/notes/<int:note_id>")
@login_required
def get_note(note_id):
    note = StudyNote.query.filter_by(
        id=note_id,
        student_id=current_user.id
    ).first()

    if not note:
        return jsonify(error="Note not found."), 404

    return jsonify(
        id=note.id,
        title=note.title,
        subject=note.subject,
        topic=note.topic,
        note_type=note.note_type,
        language=note.language,
        content=note.content
    )


@bp.delete("/api/notes/<int:note_id>")
@login_required
def delete_note(note_id):
    note = StudyNote.query.filter_by(
        id=note_id,
        student_id=current_user.id
    ).first()

    if not note:
        return jsonify(error="Note not found."), 404

    db.session.delete(note)
    db.session.commit()

    return jsonify(message="Note deleted successfully.")
    
