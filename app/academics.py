from flask import Blueprint, jsonify
from app.models import Board
bp = Blueprint("academics", __name__)
@bp.get("/api/academics/boards")
def boards():
    return jsonify(boards=[{"code":b.code,"name":b.name} for b in Board.query.filter_by(active=True).order_by(Board.name).all()])
@bp.get("/api/academics/classes")
def classes():
    return jsonify(classes=[9,10,11,12])
@bp.get("/api/academics/streams")
def streams():
    return jsonify(streams=["Science","Commerce","Humanities/Arts"])
@bp.get("/api/academics/subjects")
def subjects():
    return jsonify(subjects=["Mathematics","Physics","Chemistry","Biology","English","Hindi","History","Geography","Political Science","Economics","Accountancy","Business Studies","Computer Science","Other"])
