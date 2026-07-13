"""
Database initialisation module for TrafficPulse.

Provides:
  - `engine`        — SQLAlchemy engine (created lazily via `get_engine`)
  - `SessionLocal`  — session factory
  - `Base`          — declarative base shared by all models
  - `init_db(app)`  — creates all tables and wires the session to the Flask app
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

Base = declarative_base()

_engine = None
_SessionLocal = None


def get_engine(database_uri: str):
    """Return a cached SQLAlchemy engine for *database_uri*."""
    global _engine
    if _engine is None:
        connect_args = {}
        if database_uri.startswith("sqlite"):
            # Allow the same connection to be used across threads in dev
            connect_args["check_same_thread"] = False
        _engine = create_engine(database_uri, connect_args=connect_args)
    return _engine


def get_session_factory(engine):
    """Return a cached session factory bound to *engine*."""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return _SessionLocal


def init_db(app):
    """
    Initialise the database for *app*.

    - Reads ``SQLALCHEMY_DATABASE_URI`` from the app config.
    - Creates all tables declared on ``Base``.
    - Attaches ``db_session`` to the app so blueprints can import it.
    - Registers a teardown function to close the session after each request.
    """
    # Import models here so their classes are registered on Base before
    # create_all is called.  The import is intentionally deferred to avoid
    # circular-import issues at module load time.
    import TrafficPulse.backend.models  # noqa: F401  — side-effect import

    engine = get_engine(app.config["SQLALCHEMY_DATABASE_URI"])
    session_factory = get_session_factory(engine)

    # Expose a convenience session on the app object
    app.db_session = session_factory

    Base.metadata.create_all(bind=engine)

    @app.teardown_appcontext
    def close_session(exception=None):
        session = session_factory()
        session.close()
