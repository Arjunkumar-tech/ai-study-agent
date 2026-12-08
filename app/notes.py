
from datetime import date
import requests

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user

from app import db, limiter
from app.models import StudyNote, AIUsage

bp = Blueprint("notes", __name__)

NOTE_TYPES = {
    "summary": "Create a clear chapter summary with headings and key concepts.",
    "revision": "Create concise revision notes with definitions, formulas and key points.",
    "questions": "Create important practice questions with accurate answers.",
    "exam": "Create structured exam-oriented notes with short and long answer points."
}


def build_prompt(profile, subject, topic, note_type, language):
    class_level = profile.class_level or "not specified"
    board = profile.board.name if profile.board else "not specified"
    stream = profile.stream or "not specified"

    language_name = "Hindi" if language == "hi" else "English"

    return f"""
You are an accurate and patient academic study assistant
for Indian school students in Classes 9 to 12.

Student academic context:
Board: {board}
Class: {class_level}
Stream: {stream}
Subject: {subject}
Topic or chapter: {topic}

Required output language: {language_name}

Task:
{NOTE_TYPES[note_type]}

Important rules:
1. Use clear headings and well-organised explanations.
2. Match the difficulty to the student's class.
3. Explain concepts accurately and simply.
4. Do not invent official syllabus claims or textbook references.
5. Do not claim questions are guaranteed to appear in exams.
6. If a topic needs clarification, state the limitation honestly.
7. Make the notes useful for independent revision.
8. Do not request personal information.

Create the requested study material now.
"""


@bp.post("/api/notes/generate")
@login_required
@limiter.limit("10 per hour")
def generate_notes():
    data = request.get_json(silent=True) or {}

    subject = str(data.get("subject", "")).strip()
    topic = str(data.get("topic", "")).strip()
    note_type = str(data.get("note_type", "summary")).strip()
    language = str(data.get("language") or current_user.profile.language or "en")

    if not subject or len(subject) > 100:
        return jsonify(error="Enter a valid subject (maximum 100 characters)."), 400

    if not topic or len(topic) > 180:
        return jsonify(error="Enter a valid chapter or topic (maximum 180 characters)."), 400

    if note_type not in NOTE_TYPES:
        return jsonify(error="Invalid notes type."), 400

    if language not in ("hi", "en"):
        return jsonify(error="Language must be hi or en."), 400

    profile = current_user.profile

    if not profile or not profile.class_level:
        return jsonify(error="Please complete your academic profile first."), 400

    key = current_app.config.get("AI_API_KEY")
    model = current_app.config.get("AI_MODEL")
    base = current_app.config.get("AI_BASE_URL", "").rstrip("/")

    if not key or not model or not base:
        return jsonify(error="AI service is not configured."), 503

    today = date.today()

    try:
        usage = (
            AIUsage.query
            .filter_by(student_id=current_user.id, request_date=today)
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

        if usage.requests >= current_app.config["AI_DAILY_LIMIT"]:
            db.session.rollback()
            return jsonify(error="Daily AI usage limit reached. Try again tomorrow."), 429

        prompt = build_prompt(
            profile, subject, topic, note_type, language
        )

        response = requests.post(
            base + "/chat/completions",
            json={
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You create accurate, age-appropriate educational study notes."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3
            },
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json"
            },
            timeout=current_app.config["AI_TIMEOUT_SECONDS"]
        )

        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Empty AI response")

        title = f"{topic} - {note_type.title()}"

        note = StudyNote(
            student_id=current_user.id,
            title=title[:180],
            subject=subject,
            topic=topic,
            note_type=note_type,
            language=language,
            content=content.strip()
        )

        db.session.add(note)
        usage.requests += 1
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
            }
        ), 201

    except (requests.RequestException, ValueError, KeyError, IndexError):
        db.session.rollback()
        current_app.logger.exception("AI notes generation failed")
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
  
