"""
OceanWatch — User Model

Represents citizens, authorities, response teams, and admins.
SQLite-compatible with String-based UUIDs.
"""

import enum
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class UserRole(str, enum.Enum):
    """Enumeration of user roles in the system."""
    CITIZEN = "citizen"
    AUTHORITY = "authority"
    RESPONSE_TEAM = "response_team"
    ADMIN = "admin"


class VerificationStatus(str, enum.Enum):
    """Authority account verification states."""
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class User(Base, UUIDMixin, TimestampMixin):
    """
    Core user model supporting multi-role access control.
    """

    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_email", "email", unique=True),
        Index("ix_users_phone", "phone_number"),
        Index("ix_users_role", "role"),
        Index("ix_users_username", "username", unique=True),
    )

    # ── Identity ─────────────────────────────────────────────────────────
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    # ── Role & Verification ──────────────────────────────────────────────
    role: Mapped[str] = mapped_column(String(20), default="citizen", nullable=False)
    verification_status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    authority_badge: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # ── Profile ──────────────────────────────────────────────────────────
    full_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    profile_image: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ── Security ─────────────────────────────────────────────────────────
    security_question: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    security_answer_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # ── Session Tracking ─────────────────────────────────────────────────
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    last_login_ip: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    login_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # ── Preferences ──────────────────────────────────────────────────────
    preferences: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string

    # ── OAuth ────────────────────────────────────────────────────────────
    google_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, unique=True)

    # ── Reputation ───────────────────────────────────────────────────────
    reputation_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    total_reports: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    verified_reports: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fake_reports: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # ── Relationships ────────────────────────────────────────────────────
    reports = relationship("Report", back_populates="author", foreign_keys="Report.user_id", lazy="selectin")
    reposts = relationship("Repost", back_populates="user", lazy="selectin")
    notifications = relationship("Notification", back_populates="user", lazy="selectin")
    issued_alerts = relationship("Alert", back_populates="issuer", lazy="selectin")

    def __repr__(self) -> str:
        return f"<User {self.username} role={self.role}>"


class TokenBlacklist(Base, UUIDMixin):
    """Blacklisted JWT tokens for logout / session invalidation."""

    __tablename__ = "token_blacklist"
    __table_args__ = (
        Index("ix_token_blacklist_jti", "jti", unique=True),
    )

    jti: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    token_type: Mapped[str] = mapped_column(String(20), nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    blacklisted_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class LoginSession(Base, UUIDMixin, TimestampMixin):
    """Tracks user login sessions and devices."""

    __tablename__ = "login_sessions"

    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    device_info: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    refresh_token_jti: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_activity: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
