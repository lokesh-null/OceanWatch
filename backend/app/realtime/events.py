"""
OceanWatch — WebSocket Event Types

Standardized event payloads for real-time communication.
"""

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import UUID


class WSEventType:
    """Constants for WebSocket event types."""
    NEW_REPORT = "new_report"
    REPORT_VALIDATED = "report_validated"
    REPORT_FLAGGED_FAKE = "report_flagged_fake"
    NEW_ALERT = "new_alert"
    ALERT_CANCELLED = "alert_cancelled"
    RESPONSE_UPDATE = "response_update"
    SEVERITY_CHANGED = "severity_changed"
    REPOST = "repost"
    NOTIFICATION = "notification"
    REPORT_FORWARDED = "report_forwarded"
    HAZARD_UPDATE = "hazard_update"
    CONNECTION_ACK = "connection_ack"


def create_ws_event(
    event_type: str,
    data: Dict[str, Any],
    sender_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a standardized WebSocket event payload."""
    return {
        "event": event_type,
        "data": data,
        "sender_id": sender_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
