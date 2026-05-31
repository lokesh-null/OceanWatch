"""
OceanWatch — Report Model

Core hazard report model with geospatial support (lat/lon),
media attachments, and repost tracking.

PostGIS Geography columns are used only when PostgreSQL is configured.
SQLite uses plain lat/lon float columns for development.
"""

import enum
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class HazardType(str, enum.Enum):
    """Supported ocean hazard categories."""
    HIGH_TIDE = "high_tide"
    STORM = "storm"
    OIL_SPILL = "oil_spill"
    DEAD_MARINE_LIFE = "dead_marine_life"
    COASTAL_FLOODING = "coastal_flooding"
    TSUNAMI_INDICATOR = "tsunami_indicator"
    ILLEGAL_WASTE_DUMPING = "illegal_waste_dumping"
    CYCLONE = "cyclone"
    DANGEROUS_WAVES = "dangerous_waves"
    COASTAL_EROSION = "coastal_erosion"
    MARINE_POLLUTION = "marine_pollution"
    OTHER = "other"


class SeverityLevel(str, enum.Enum):
    """Hazard severity classification."""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"
    CATASTROPHIC = "catastrophic"


class ReportStatus(str, enum.Enum):
    """Report lifecycle status."""
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    VALIDATED = "validated"
    FORWARDED = "forwarded"
    RESOLVED = "resolved"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class ValidationStatus(str, enum.Enum):
    """Authority validation states."""
    PENDING = "pending"
    VERIFIED = "verified"
    DISPUTED = "disputed"
    FAKE = "fake"


class Report(Base, UUIDMixin, TimestampMixin):
    """
    Hazard report submitted by citizens.

    Contains geospatial coordinates, media attachments,
    authority validation workflow, and engagement metrics.
    """

    __tablename__ = "reports"
    __table_args__ = (
        Index("ix_reports_user_id", "user_id"),
        Index("ix_reports_hazard_type", "hazard_type"),
        Index("ix_reports_severity", "severity_level"),
        Index("ix_reports_status", "status"),
        Index("ix_reports_validation", "validation_status"),
        Index("ix_reports_created_at", "created_at"),
    )

    # ── Author ───────────────────────────────────────────────────────────
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    # ── Content ──────────────────────────────────────────────────────────
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    hazard_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity_level: Mapped[str] = mapped_column(String(20), default="moderate", nullable=False)

    # ── Geospatial ───────────────────────────────────────────────────────
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    location_name: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)

    # ── Status & Validation ──────────────────────────────────────────────
    status: Mapped[str] = mapped_column(String(20), default="submitted", nullable=False)
    validation_status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    validated_by: Mapped[Optional[str]] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=True,
    )
    validated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # ── Engagement ───────────────────────────────────────────────────────
    repost_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    view_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # ── Response Team ────────────────────────────────────────────────────
    forwarded_to_response_team: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # ── Fake Detection ───────────────────────────────────────────────────
    fake_report_flag: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    fake_probability_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # ── Metadata ─────────────────────────────────────────────────────────
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string
    weather_conditions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string

    # ── Relationships ────────────────────────────────────────────────────
    author = relationship("User", back_populates="reports", foreign_keys=[user_id])
    media = relationship(
        "ReportMedia", back_populates="report", cascade="all, delete-orphan", lazy="selectin"
    )
    reposts = relationship(
        "Repost", back_populates="report", cascade="all, delete-orphan", lazy="selectin"
    )
    responses = relationship(
        "Response", back_populates="report", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Report {self.title[:30]} hazard={self.hazard_type}>"


class ReportMedia(Base, UUIDMixin):
    """Media attachments (images/videos) for hazard reports."""

    __tablename__ = "report_media"
    __table_args__ = (
        Index("ix_report_media_report_id", "report_id"),
    )

    report_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("reports.id", ondelete="CASCADE"),
        nullable=False,
    )
    media_url: Mapped[str] = mapped_column(String(500), nullable=False)
    media_type: Mapped[str] = mapped_column(String(20), nullable=False)  # image | video
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    file_size_bytes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    mime_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    width: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    height: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # ── Relationships ────────────────────────────────────────────────────
    report = relationship("Report", back_populates="media")

    def __repr__(self) -> str:
        return f"<ReportMedia {self.media_type} report={self.report_id}>"


class Repost(Base, UUIDMixin):
    """Tracks report reposts (amplification by citizens)."""

    __tablename__ = "reposts"
    __table_args__ = (
        Index("ix_reposts_user_report", "user_id", "report_id", unique=True),
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    report_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("reports.id", ondelete="CASCADE"),
        nullable=False,
    )
    reposted_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # ── Relationships ────────────────────────────────────────────────────
    user = relationship("User", back_populates="reposts")
    report = relationship("Report", back_populates="reposts")

    def __repr__(self) -> str:
        return f"<Repost user={self.user_id} report={self.report_id}>"
