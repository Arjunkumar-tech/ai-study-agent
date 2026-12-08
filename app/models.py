from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

def utcnow():
    return datetime.now(timezone.utc)

class Student(UserMixin, db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(80), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    profile = db.relationship("StudentProfile", backref="student", uselist=False, cascade="all, delete-orphan")
    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method="scrypt")
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Board(db.Model):
    __tablename__ = "boards"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    active = db.Column(db.Boolean, default=True, nullable=False)

class Subject(db.Model):
    __tablename__ = "subjects"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class StudentProfile(db.Model):
    __tablename__ = "student_profiles"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), unique=True, nullable=False)
    board_id = db.Column(db.Integer, db.ForeignKey("boards.id"), nullable=True)
    class_level = db.Column(db.Integer, nullable=True)
    stream = db.Column(db.String(40), nullable=True)
    academic_session = db.Column(db.String(20), nullable=True)
    language = db.Column(db.String(2), default="en", nullable=False)
    subjects = db.Column(db.JSON, default=list, nullable=False)
    board = db.relationship("Board")

class Conversation(db.Model):
    __tablename__ = "conversations"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(160), default="New study session", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    messages = db.relationship("Message", backref="conversation", cascade="all, delete-orphan", order_by="Message.id")

class Message(db.Model):
    __tablename__ = "chat_messages"
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

class AIUsage(db.Model):
    __tablename__ = "ai_usage"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    request_date = db.Column(db.Date, nullable=False, index=True)
    requests = db.Column(db.Integer, default=0, nullable=False)
    estimated_tokens = db.Column(db.Integer, default=0, nullable=False)

class AdminUser(db.Model):
    __tablename__ = "admin_users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True, nullable=False)
    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method="scrypt")
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
class StudyNote(db.Model):
    __tablename__ = "study_notes"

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
    note_type = db.Column(db.String(40), nullable=False)
    language = db.Column(db.String(2), nullable=False, default="en")
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utcnow,
        nullable=False
    )
    
