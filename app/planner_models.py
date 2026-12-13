from datetime import datetime, timezone
from app import db


def utcnow():
    return datetime.now(timezone.utc)


class StudyGoal(db.Model):
    __tablename__ = "study_goals"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    daily_target_minutes = db.Column(
        db.Integer, nullable=False, default=60
    )
    weekly_target_days = db.Column(
        db.Integer, nullable=False, default=5
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
        nullable=False
    )


class StudyTask(db.Model):
    __tablename__ = "study_tasks"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    title = db.Column(db.String(160), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    topic = db.Column(db.String(180), nullable=False, default="")
    task_date = db.Column(db.Date, nullable=False, index=True)
    duration_minutes = db.Column(
        db.Integer, nullable=False, default=30
    )
    difficulty = db.Column(
        db.String(20), nullable=False, default="medium"
    )
    completed = db.Column(
        db.Boolean, nullable=False, default=False
    )
    completed_at = db.Column(
        db.DateTime(timezone=True), nullable=True
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )

    __table_args__ = (
        db.Index(
            "ix_study_tasks_student_date",
            "student_id",
            "task_date"
        ),
    )
  
