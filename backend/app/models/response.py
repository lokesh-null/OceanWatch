"""
OceanWatch — Response Model (SQLite-compatible)
"""

import enum
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class ResponseStatus(str, enum.Enum):
    ASSIGNED = "assigned"
    RECEIVED = "received"
    EN_ROUTE = "en_route"
    ACTIVE = "active"
    RESOLVED = "resolved"
    ESCALATED = "escalated"
    CANCELLED = "cancelled"


class Response(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "responses"
    __table_args__ = (
        Index("ix_responses_report_id", "report_id"),
        Index("ix_responses_team_id", "response_team_id"),
        Index("ix_responses_status", "response_status"),
    )

    report_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    response_team_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False
    )
    assigned_by: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False
    )
    response_status: Mapped[str] = mapped_column(String(20), default="assigned", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    field_updates: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    resolution_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    acknowledged_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    estimated_arrival: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    priority_level: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    report = relationship("Report", back_populates="responses")
    response_team = relationship("User", foreign_keys=[response_team_id])
    assigner = relationship("User", foreign_keys=[assigned_by])

    def __repr__(self) -> str:
        return f"<Response report={self.report_id} status={self.response_status}>"
