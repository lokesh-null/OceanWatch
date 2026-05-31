"""OceanWatch — Alert Schemas"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CreateAlertRequest(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    danger_level: str
    target_region: str
    instructions: Optional[str] = None
    target_coordinates: Optional[dict] = None
    affected_radius_km: Optional[float] = None
    expires_at: Optional[datetime] = None
    is_pinned: bool = False
    multilingual_content: Optional[dict] = None
    related_report_id: Optional[str] = None


class AlertResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    issued_by: str
    title: str
    description: str
    instructions: Optional[str] = None
    danger_level: str
    target_region: str
    alert_status: str = "active"
    is_pinned: bool = False
    expires_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
