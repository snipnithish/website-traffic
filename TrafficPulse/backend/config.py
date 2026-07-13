"""
Configuration classes for the TrafficPulse Flask application.
Reads sensitive values from environment variables for production use.
"""

import os


class BaseConfig:
    """Shared configuration values."""
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(BaseConfig):
    """SQLite-backed development configuration."""
    DEBUG = True
    # Resolve path relative to this file so it works regardless of cwd
    _db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "database")
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or f"sqlite:///{os.path.join(_db_dir, 'trafficpulse.db')}"
    )


class ProductionConfig(BaseConfig):
    """MySQL-backed production configuration — all values from environment."""
    DEBUG = False
    _host = os.environ.get("MYSQL_HOST", "localhost")
    _port = os.environ.get("MYSQL_PORT", "3306")
    _user = os.environ.get("MYSQL_USER", "trafficpulse")
    _password = os.environ.get("MYSQL_PASSWORD", "")
    _database = os.environ.get("MYSQL_DATABASE", "trafficpulse")
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or f"mysql+pymysql://{_user}:{_password}@{_host}:{_port}/{_database}"
    )


# Map name strings to config classes for easy selection
config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}
