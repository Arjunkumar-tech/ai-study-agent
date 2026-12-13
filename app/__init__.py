
import os

from flask import Flask, jsonify, request, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.middleware.proxy_fix import ProxyFix

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["300 per hour"]
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app(test_config=None):
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder=os.path.join(BASE_DIR, "templates"),
        static_folder=os.path.join(BASE_DIR, "static"),
        static_url_path="/static"
    )

    app.config.from_object("app.config.Config")

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    if app.config.get("TRUST_PROXY"):
        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=1,
            x_proto=1,
            x_host=1
        )

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    login_manager.login_view = "auth.login"

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith("/api/"):
            return jsonify(error="Authentication required"), 401
        return redirect(url_for("auth.login"))

    from app.models import (
        Student,
        StudentProfile,
        Board,
        Subject,
        Conversation,
        Message,
        AdminUser,
        AIUsage,
        StudyNote
    )

    from app.practice_models import (
        PracticeTest,
        PracticeAttempt
    )

    from app.planner_models import (
        StudyGoal,
        StudyTask
    )

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Student, int(user_id))

    @app.get("/")
    def landing():
        return render_template("landing.html")

    from app.auth import bp as auth_bp
    from app.students import bp as students_bp
    from app.academics import bp as academics_bp
    from app.tutor import bp as tutor_bp
    from app.admin import bp as admin_bp
    from app.notes import bp as notes_bp
    from app.practice import bp as practice_bp
    from app.practice_insights import bp as practice_insights_bp
    from app.planner import bp as planner_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(academics_bp)
    app.register_blueprint(tutor_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(notes_bp)
    app.register_blueprint(practice_bp)
    app.register_blueprint(practice_insights_bp)
    app.register_blueprint(planner_bp)

    @app.get("/api/health")
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify(
                status="ok",
                database="connected"
            )
        except Exception:
            app.logger.exception("Health check database failure")
            return jsonify(
                status="degraded",
                database="unavailable"
            ), 503

    with app.app_context():
        db.create_all()

        from app.seed import seed_boards
        seed_boards()

    return app
        
