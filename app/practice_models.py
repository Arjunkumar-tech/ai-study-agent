from datetime import datetime, timezone

from app import db


def utcnow():
    return datetime.now(timezone.utc)


class PracticeTest(db.Model):
    __tablename__ = "practice_tests"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    title = db.Column(db.String(180), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    topic = db.Column(db.String(180), nullable=False)
    language = db.Column(db.String(2), nullable=False, default="en")
    difficulty = db.Column(db.String(20), nullable=False, default="mixed")
    questions = db.Column(db.JSON, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )

    attempts = db.relationship(
        "PracticeAttempt",
        backref="practice_test",
        cascade="all, delete-orphan",
        order_by="PracticeAttempt.id.desc()"
    )


class PracticeAttempt(db.Model):
    __tablename__ = "practice_attempts"

    id = db.Column(db.Integer, primary_key=True)
    practice_test_id = db.Column(
        db.Integer,
        db.ForeignKey("practice_tests.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    answers = db.Column(db.JSON, nullable=False, default=dict)
    score = db.Column(db.Integer, nullable=False, default=0)
    total_questions = db.Column(db.Integer, nullable=False)
    percentage = db.Column(db.Float, nullable=False, default=0)
    feedback = db.Column(db.JSON, nullable=False, default=list)
    submitted_at = db.Column(
        db.DateTime(timezone=True),
        default=utcnow,
        nullable=False
  )
