"""OceanWatch — Response Schemas"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class UpdateResponseRequest(BaseModel):
    response_status: str
    notes: Optional[str] = None
    resolution_summary: Optional[str] = None
    field_updates: Optional[dict] = None


class ResponseItemResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    report_id: str
    response_team_id: str
    assigned_by: str
    response_status: str
    notes: Optional[str] = None
    priority_level: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
