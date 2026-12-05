from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from app import db
from app.models import StudentProfile, Board, Conversation
bp = Blueprint("students", __name__)
@bp.get("/dashboard")
@login_required
def dashboard(): return render_template("dashboard.html", student=current_user)
@bp.get("/api/student/profile")
@login_required
def get_profile():
    p=current_user.profile
    return jsonify(display_name=current_user.display_name,email=current_user.email,
        board=p.board.code if p.board else None,class_level=p.class_level,stream=p.stream,
        academic_session=p.academic_session,language=p.language,subjects=p.subjects or [])
@bp.put("/api/student/profile")
@login_required
def update_profile():
    data=request.get_json(silent=True) or {}
    p=current_user.profile
    board_code=data.get("board")
    board=Board.query.filter_by(code=board_code,active=True).first() if board_code else None
    if board_code and not board: return jsonify(error="Invalid board"),400
    try: cls=int(data.get("class_level"))
    except (TypeError,ValueError): return jsonify(error="Class must be 9, 10, 11 or 12"),400
    if cls not in (9,10,11,12): return jsonify(error="Class must be 9, 10, 11 or 12"),400
    lang=data.get("language","en")
    if lang not in ("hi","en"): return jsonify(error="Language must be hi or en"),400
    stream=data.get("stream")
    if cls in (9,10): stream=None
    elif stream not in (None,"Science","Commerce","Humanities/Arts"): return jsonify(error="Invalid stream"),400
    subjects=data.get("subjects",[])
    if not isinstance(subjects,list) or len(subjects)>20 or not all(isinstance(x,str) and len(x)<=100 for x in subjects):
        return jsonify(error="Invalid subjects"),400
    p.board=board;p.class_level=cls;p.stream=stream;p.academic_session=str(data.get("academic_session",""))[:20] or None
    p.language=lang;p.subjects=subjects
    db.session.commit()
    return jsonify(message="Profile updated")
@bp.get("/api/student/dashboard")
@login_required
def dashboard_data():
    return jsonify(recent_conversations=[{"id":c.id,"title":c.title} for c in Conversation.query.filter_by(student_id=current_user.id).order_by(Conversation.id.desc()).limit(5)])
