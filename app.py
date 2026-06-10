"""
app.py
------
Application factory for the Smart Traffic Violation Logger.

Usage
-----
  python app.py              → starts development server
  flask --app app run        → alternative via Flask CLI

The create_app() factory pattern keeps the app testable and
avoids circular imports by only referencing extensions after
the app object exists.
"""

import os
from flask import Flask, redirect, url_for
from flask_login import LoginManager

from config import config_map, DevelopmentConfig
from models import db
from models.user import User
from models.violation import Violation


def create_app(config_name: str = "development") -> Flask:
    """
    Create and configure the Flask application.

    Parameters
    ----------
    config_name : str
        One of 'development', 'production', or 'testing'.

    Returns
    -------
    Flask
        The configured application instance.
    """
    app = Flask(__name__)

    # ── Load configuration ────────────────────────────────────────────────────
    cfg = config_map.get(config_name, DevelopmentConfig)
    app.config.from_object(cfg)

    # Ensure the QR code folder exists at startup
    os.makedirs(app.config["QR_CODE_FOLDER"], exist_ok=True)

    # ── Initialise extensions ─────────────────────────────────────────────────
    db.init_app(app)

    # ── Flask-Login setup ─────────────────────────────────────────────────────
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "admin.login"          # redirect if not authed
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id: str):
        """Tell Flask-Login how to reload a user from the session."""
        return User.query.get(int(user_id))

    # ── Register Blueprints ───────────────────────────────────────────────────
    from routes.violations import violations_bp
    from routes.admin import admin_bp
    from routes.public import public_bp

    app.register_blueprint(violations_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(public_bp)

    # ── Context processor: inject 'now' into every template ──────────────────
    from datetime import datetime as _dt

    @app.context_processor
    def inject_now():
        """Make `now` available in all Jinja2 templates (e.g. {{ now.year }})."""
        return {"now": _dt.utcnow()}

    # ── Root redirect ─────────────────────────────────────────────────────────
    @app.route("/")
    def index():
        """Redirect the root URL to the admin dashboard."""
        return redirect(url_for("admin.dashboard"))

    # ── Create DB tables and seed admin user ──────────────────────────────────
    with app.app_context():
        db.create_all()
        _seed_admin()

    return app


def _seed_admin() -> None:
    """
    Create a default admin account if no users exist.
    Credentials: admin / admin123  ← change after first login!
    """
    if User.query.count() == 0:
        admin = User(username="admin", email="admin@traffic.gov")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("✅ Default admin created → username: admin | password: admin123")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    env = os.environ.get("FLASK_ENV", "development")
    application = create_app(env)
    application.run(debug=True, host="0.0.0.0", port=5000)
