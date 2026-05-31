"""OceanWatch — Notification Schemas"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    user_id: str
    type: str
    title: str
    message: str
    is_read: bool = False
    reference_id: Optional[str] = None
    reference_type: Optional[str] = None
    created_at: Optional[datetime] = None


class MarkReadRequest(BaseModel):
    notification_ids: List[str]
