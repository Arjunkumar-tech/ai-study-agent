
from datetime import date
import requests

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user

from app import db, limiter
from app.models import StudyNote, AIUsage

bp = Blueprint("notes", __name__)

NOTE_TYPES = {
    "summary": """
Create a complete, topic-specific chapter summary.
Include:
1. Topic introduction and definition.
2. Important concepts and explanations.
3. Key formulas, rules or principles where relevant.
4. Important terms and their meanings.
5. At least one relevant example where applicable.
6. Quick revision points.
Do not replace subject content with generic study advice.
""",
    "revision": """
Create high-quality revision notes for the exact topic.
Include:
1. Short definitions.
2. Important facts and concepts.
3. Formulas, equations and rules where relevant.
4. Important differences and comparisons.
5. Memory-friendly key points.
6. A final quick-revision checklist.
Keep the notes concise but academically useful.
""",
    "questions": """
Create important topic-specific practice questions with answers.
Include:
1. At least 5 short-answer questions with answers.
2. At least 5 conceptual or application questions with answers.
3. At least 3 long-answer questions with structured answers.
4. Include numerical problems if relevant to the subject.
5. Explain the reasoning behind answers where useful.
Never invent guaranteed exam questions.
""",
    "exam": """
Create detailed exam-oriented notes for the exact topic.
Include:
1. Important definitions.
2. Main concepts with clear explanations.
3. Important formulas, diagrams to draw or equations where relevant.
4. Short-answer preparation.
5. Long-answer preparation.
6. Solved examples where applicable.
7. Common mistakes students should avoid.
8. Final exam revision checklist.
Do not claim that any question is guaranteed to appear.
"""
}


def build_prompt(profile, subject, topic, note_type, language):
    class_level = profile.class_level or "not specified"
    board = profile.board.name if profile.board else "not specified"
    stream = profile.stream or "not specified"

    language_name = "Hindi" if language == "hi" else "English"

    return f"""
You are an expert Indian school teacher, subject specialist,
and academic study-material creator for Classes 9 to 12.

STUDENT ACADEMIC CONTEXT:
Board: {board}
Class: {class_level}
Stream: {stream}
Subject: {subject}
Exact chapter or topic: {topic}

OUTPUT LANGUAGE: {language_name}

YOUR TASK:
{NOTE_TYPES[note_type]}

STRICT ACADEMIC QUALITY RULES:

1. Write about the exact subject and topic provided.
2. Every heading and explanation must be relevant to that topic.
3. Never produce generic motivational advice instead of academic content.
4. Match the explanation level to the student's class.
5. Explain difficult concepts in simple, student-friendly language.
6. For Mathematics and Science, show formulas and step-by-step
   solved examples whenever relevant.
7. For numerical problems, show the calculation steps and final answer.
8. For theoretical subjects, explain important concepts with examples.
9. Use correct terminology, facts, equations and definitions.
10. Do not invent facts, formulas, textbook references or syllabus claims.
11. If the topic is ambiguous, briefly state the assumption you are making.
12. Do not claim questions are guaranteed to appear in an examination.
13. Do not include irrelevant advice or filler paragraphs.
14. Use readable headings, numbered sections and bullet points.
15. In Hindi mode, write explanations in natural Devanagari Hindi.
    Keep standard scientific and mathematical symbols unchanged.
16. Make the output useful for actual learning and examination revision.

OUTPUT REQUIREMENT:
Start directly with the topic title.
Produce complete, detailed and topic-specific study material.
Do not explain these instructions.
"""


@bp.post("/api/notes/generate")
@login_required
@limiter.limit("10 per hour")
def generate_notes():
    data = request.get_json(silent=True) or {}

    subject = str(data.get("subject", "")).strip()
    topic = str(data.get("topic", "")).strip()
    note_type = str(data.get("note_type", "summary")).strip()
    language = str(
        data.get("language") or current_user.profile.language or "en"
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

    profile = current_user.profile

    if not profile or not profile.class_level:
        return jsonify(
            error="Please complete your academic profile first."
        ), 400

    key = current_app.config.get("AI_API_KEY")
    model = current_app.config.get("AI_MODEL")
    base = current_app.config.get("AI_BASE_URL", "").rstrip("/")

    if not key or not model or not base:
        return jsonify(error="AI service is not configured."), 503

    today = date.today()

    try:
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

        if usage.requests >= current_app.config["AI_DAILY_LIMIT"]:
            db.session.rollback()
            return jsonify(
                error="Daily AI usage limit reached. Try again tomorrow."
            ), 429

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
                        "content": (
                            "You are a highly capable Indian school "
                            "subject teacher. Generate accurate, "
                            "detailed and topic-specific educational "
                            "material. Never substitute generic advice "
                            "for the requested academic content."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.2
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

    except (
        requests.RequestException,
        ValueError,
        KeyError,
        IndexError,
        TypeError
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
    
