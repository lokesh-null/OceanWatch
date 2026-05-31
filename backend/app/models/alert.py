"""
OceanWatch — Alert Model (SQLite-compatible)
"""

import enum
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey, Index, String, Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class DangerLevel(str, enum.Enum):
    ADVISORY = "advisory"
    WATCH = "watch"
    WARNING = "warning"
    EMERGENCY = "emergency"
    CATASTROPHIC = "catastrophic"


class AlertStatus(str, enum.Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    RESOLVED = "resolved"


class Alert(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "alerts"
    __table_args__ = (
        Index("ix_alerts_issued_by", "issued_by"),
        Index("ix_alerts_danger_level", "danger_level"),
        Index("ix_alerts_status", "alert_status"),
        Index("ix_alerts_created_at", "created_at"),
    )

    issued_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    danger_level: Mapped[str] = mapped_column(String(20), nullable=False)
    target_region: Mapped[str] = mapped_column(String(300), nullable=False)
    target_coordinates: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    affected_radius_km: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    alert_status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    multilingual_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    related_report_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("reports.id"), nullable=True
    )

    issuer = relationship("User", back_populates="issued_alerts")

    def __repr__(self) -> str:
        return f"<Alert {self.title[:30]} level={self.danger_level}>"
