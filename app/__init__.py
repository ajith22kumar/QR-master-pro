"""
app/__init__.py
Application factory for QRMaster Pro.
"""

import os
from flask import Flask

from config import config_map
from app.extensions import db, login_manager, csrf, migrate


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_CONFIG", "development")
    app = Flask(__name__)
    app.config.from_object(config_map[config_name])

    # Make sure upload directories exist
    os.makedirs(app.config["QR_FOLDER"], exist_ok=True)
    os.makedirs(app.config["LOGO_FOLDER"], exist_ok=True)

    # Init extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)

    # Import models so Flask-Migrate / SQLAlchemy can see them
    from app.models import user, qrcode  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    # Register blueprints
    from app.auth.routes import auth_bp
    from app.qr.routes import qr_bp
    from app.dashboard.routes import dashboard_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(qr_bp)
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")

    # Landing page route
    from flask import render_template

    @app.route("/")
    def landing():
        return render_template("landing.html")

    # Friendly error pages
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def too_large(e):
        return render_template("errors/413.html"), 413

    # Inject current year into all templates (footer, etc.)
    @app.context_processor
    def inject_globals():
        from datetime import datetime
        return {"current_year": datetime.utcnow().year}

    return app
