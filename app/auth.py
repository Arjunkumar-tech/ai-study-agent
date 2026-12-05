from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db, limiter
from app.models import Student, StudentProfile
from sqlalchemy.exc import IntegrityError
bp = Blueprint("auth", __name__)

@bp.get("/register")
def register_page(): return render_template("register.html")
@bp.post("/api/auth/register")
@limiter.limit("5 per hour")
def register():
    data = request.get_json(silent=True) or request.form
    name = str(data.get("display_name","")).strip()
    email = str(data.get("email","")).strip().lower()
    password = str(data.get("password",""))
    if not name or len(name)>80 or "@" not in email or len(email)>254 or len(password)<10:
        return jsonify(error="Provide a valid name/email and a password of at least 10 characters."), 400
    student = Student(email=email, display_name=name)
    student.set_password(password)
    db.session.add(student)
    try:
        db.session.flush()
        db.session.add(StudentProfile(student_id=student.id))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Unable to create account with these details."), 409
    login_user(student)
    return jsonify(message="Account created", redirect="/dashboard"), 201

@bp.get("/login")
def login_page(): return render_template("login.html")
@bp.post("/api/auth/login")
@limiter.limit("10 per minute")
def login():
    data = request.get_json(silent=True) or request.form
    email = str(data.get("email","")).strip().lower()
    password = str(data.get("password",""))
    user = Student.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify(error="Invalid email or password."), 401
    login_user(user)
    return jsonify(message="Logged in", redirect="/dashboard")
@bp.post("/api/auth/logout")
@login_required
def logout():
    logout_user()
    return jsonify(message="Logged out")
