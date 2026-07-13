"""
TrafficPulse Flask application entry point.

Initialises the app, registers all blueprints, configures Flask-Login,
Flask-CORS, and calls init_db() so tables are created on first startup.
"""

import os
from flask import Flask, send_from_directory
from flask_login import LoginManager
from flask_cors import CORS

from TrafficPulse.backend.config import config_map, DevelopmentConfig
from TrafficPulse.backend.database import init_db

# Blueprint imports
from TrafficPulse.backend.auth import auth_bp
from TrafficPulse.backend.websites import websites_bp
from TrafficPulse.backend.tracking import tracking_bp
from TrafficPulse.backend.analytics import analytics_bp
from TrafficPulse.backend.reports import reports_bp
from TrafficPulse.backend.admin import admin_bp

login_manager = LoginManager()


def create_app(config_name: str | None = None) -> Flask:
    """
    Application factory.

    Args:
        config_name: One of ``"development"`` or ``"production"``.
                     Defaults to the ``FLASK_ENV`` environment variable,
                     falling back to ``"development"``.

    Returns:
        A fully configured :class:`flask.Flask` instance.
    """
    app = Flask(
        __name__,
        static_folder=os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "frontend"
        ),
        static_url_path="",
    )

    # --- Configuration ---
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")
    cfg_class = config_map.get(config_name, DevelopmentConfig)
    app.config.from_object(cfg_class)

    # --- Extensions ---
    CORS(app, supports_credentials=True)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # User loader is registered here; the actual User model is imported once
    # models are fully implemented in task 2.
    @login_manager.user_loader
    def load_user(user_id):
        try:
            from TrafficPulse.backend.models import User  # noqa: PLC0415
            session = app.db_session()
            return session.get(User, int(user_id))
        except Exception:
            return None

    # --- Blueprints ---
    app.register_blueprint(auth_bp)
    app.register_blueprint(websites_bp)
    app.register_blueprint(tracking_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(admin_bp)

    # --- Static route: tracker.js ---
    @app.route("/tracker.js")
    def serve_tracker():
        """Serve the embeddable tracker script from the frontend/js directory."""
        js_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "js"
        )
        return send_from_directory(js_dir, "tracker.js")

    # --- Database ---
    init_db(app)

    return app


# Allow running directly with `python app.py` during development
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
