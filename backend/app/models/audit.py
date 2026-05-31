"""OceanWatch — Audit Log & Analytics Cache (SQLite-compatible)"""

import enum
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, UUIDMixin


class AuditAction(str, enum.Enum):
    REPORT_VALIDATED = "report_validated"
    REPORT_REJECTED = "report_rejected"
    REPORT_FLAGGED_FAKE = "report_flagged_fake"
    REPORT_DELETED = "report_deleted"
    REPORT_FORWARDED = "report_forwarded"
    ALERT_ISSUED = "alert_issued"
    ALERT_CANCELLED = "alert_cancelled"
    USER_SUSPENDED = "user_suspended"
    USER_ACTIVATED = "user_activated"
    AUTHORITY_APPROVED = "authority_approved"
    RESPONSE_ASSIGNED = "response_assigned"
    RESPONSE_RESOLVED = "response_resolved"
    SETTINGS_CHANGED = "settings_changed"


class AuditLog(Base, UUIDMixin):
    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_action", "action"),
        Index("ix_audit_actor", "actor_id"),
        Index("ix_audit_created", "created_at"),
    )

    actor_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    action: Mapped[str] = mapped_column(String(30), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(36), nullable=False)
    details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    def __repr__(self) -> str:
        return f"<AuditLog {self.action} by={self.actor_id}>"


class AnalyticsCache(Base, UUIDMixin):
    __tablename__ = "analytics_cache"
    __table_args__ = (
        Index("ix_analytics_metric", "metric_name"),
        Index("ix_analytics_computed", "computed_at"),
    )

    metric_name: Mapped[str] = mapped_column(String(100), nullable=False)
    metric_data: Mapped[str] = mapped_column(Text, nullable=False)  # JSON
    region: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    time_range: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    computed_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<AnalyticsCache {self.metric_name}>"
