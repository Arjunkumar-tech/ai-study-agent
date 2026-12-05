from flask import Blueprint, request, jsonify, current_app, session, redirect
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, limiter
from app.models import AdminUser, Student, AIUsage
from flask_login import login_required, current_user
from functools import wraps
bp=Blueprint("admin",__name__,url_prefix="/admin")
def admin_required(fn):
    @wraps(fn)
    def wrapped(*args,**kwargs):
        aid=session.get("admin_id")
        admin=db.session.get(AdminUser,aid) if aid else None
        if not admin or not admin.active:return jsonify(error="Admin authentication required"),401
        return fn(*args,**kwargs)
    return wrapped
@bp.post("/setup")
@limiter.limit("3 per hour")
def setup():
    token=current_app.config.get("ADMIN_SETUP_TOKEN")
    if not token or not request.headers.get("X-Admin-Setup-Token") or request.headers.get("X-Admin-Setup-Token")!=token:
        return jsonify(error="Setup not available or unauthorized"),403
    if AdminUser.query.first():return jsonify(error="Admin already initialized"),409
    d=request.get_json(silent=True) or {}
    email=str(d.get("email","")).lower().strip();password=str(d.get("password",""))
    if "@" not in email or len(password)<14:return jsonify(error="Valid email and password of at least 14 characters required"),400
    a=AdminUser(email=email);a.set_password(password);db.session.add(a);db.session.commit()
    return jsonify(message="Admin initialized"),201
@bp.post("/login")
@limiter.limit("5 per minute")
def login():
    d=request.get_json(silent=True) or {}
    a=AdminUser.query.filter_by(email=str(d.get("email","")).lower().strip(),active=True).first()
    if not a or not a.check_password(str(d.get("password",""))):return jsonify(error="Invalid credentials"),401
    session.clear();session["admin_id"]=a.id
    return jsonify(message="Admin logged in")
@bp.post("/logout")
@admin_required
def logout():
    session.pop("admin_id",None);return jsonify(message="Admin logged out")
@bp.get("/api/overview")
@admin_required
def overview():
    return jsonify(students=Student.query.count(),admins=AdminUser.query.count(),ai_requests_today=sum(x.requests for x in AIUsage.query.all()))
