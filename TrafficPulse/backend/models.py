"""
SQLAlchemy ORM models for the TrafficPulse Analytics Platform.

Tables:
  - users    — registered Website_Owners and Admins
  - websites — web properties belonging to users
  - visitors — individual visit events tracked per website

Cascade behaviour:
  - Deleting a User cascades to their Websites (ON DELETE CASCADE)
  - Deleting a Website cascades to its Visitors (ON DELETE CASCADE)

Satisfies:
  - Requirements 3.1  (Website records with unique IDs)
  - Requirements 4.3  (Visitor record persistence)
  - Requirements 11.3 (Admin cascade delete website + visitors)
  - Requirements 11.4 (Admin cascade delete user + websites + visitors)
"""

from datetime import datetime, date, time
from decimal import Decimal

from flask_login import UserMixin
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    Time,
)

from TrafficPulse.backend.database import Base


# ---------------------------------------------------------------------------
# User model
# ---------------------------------------------------------------------------

class User(UserMixin, Base):
    """Registered platform user (Website_Owner or Admin)."""

    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    company_name = Column(String(120), nullable=True)
    role = Column(String(20), nullable=False, default="owner")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Flask-Login requires `get_id()` to return a string identifier.
    # The default UserMixin implementation calls `self.id`; we override it
    # here because our PK is named `user_id`, not `id`.
    def get_id(self):
        return str(self.user_id)

    def __repr__(self):  # pragma: no cover
        return f"<User user_id={self.user_id!r} email={self.email!r} role={self.role!r}>"


# ---------------------------------------------------------------------------
# Website model
# ---------------------------------------------------------------------------

class Website(Base):
    """Web property registered by a User."""

    __tablename__ = "websites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    website_id = Column(String(10), unique=True, nullable=False)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
    )
    website_name = Column(String(255), nullable=False)
    website_url = Column(String(500), nullable=False)
    category = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    tracking_code = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Index on user_id to speed up "list websites for a given owner" queries
    __table_args__ = (
        Index("ix_websites_user_id", "user_id"),
    )

    def __repr__(self):  # pragma: no cover
        return (
            f"<Website id={self.id!r} website_id={self.website_id!r} "
            f"user_id={self.user_id!r}>"
        )


# ---------------------------------------------------------------------------
# Visitor model
# ---------------------------------------------------------------------------

class Visitor(Base):
    """Individual visit event recorded by the tracking snippet."""

    __tablename__ = "visitors"

    visitor_id = Column(Integer, primary_key=True, autoincrement=True)
    website_id = Column(
        String(10),
        ForeignKey("websites.website_id", ondelete="CASCADE"),
        nullable=False,
    )
    visit_date = Column(Date, nullable=False)
    visit_time = Column(Time, nullable=False)
    traffic_source = Column(String(50), nullable=False)
    referrer = Column(String(500), nullable=True)
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    browser = Column(String(100), nullable=True)
    operating_system = Column(String(100), nullable=True)
    device = Column(String(50), nullable=True)
    screen_resolution = Column(String(20), nullable=True)
    pages_viewed = Column(Integer, nullable=False, default=1)
    session_duration = Column(Integer, nullable=False, default=0)
    bounce = Column(Boolean, nullable=False, default=False)
    conversion = Column(Boolean, nullable=False, default=False)
    revenue = Column(Numeric(10, 2), nullable=False, default=Decimal("0.00"))

    # Composite indexes for the primary analytics query patterns
    __table_args__ = (
        Index("ix_visitors_website_id_visit_date", "website_id", "visit_date"),
        Index("ix_visitors_website_id_traffic_source", "website_id", "traffic_source"),
    )

    def __repr__(self):  # pragma: no cover
        return (
            f"<Visitor visitor_id={self.visitor_id!r} "
            f"website_id={self.website_id!r} "
            f"visit_date={self.visit_date!r}>"
        )
