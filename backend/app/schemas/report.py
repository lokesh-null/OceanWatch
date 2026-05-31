"""OceanWatch — Report Schemas (SQLite-compatible)"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ReportMediaResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    media_url: str
    media_type: str
    thumbnail_url: Optional[str] = None
    uploaded_at: Optional[datetime] = None


class ReportAuthorResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    username: str
    profile_image: Optional[str] = None
    role: str
    authority_badge: Optional[str] = None
    reputation_score: float = 0


class CreateReportRequest(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)
    hazard_type: str
    severity_level: str = "moderate"
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: Optional[str] = Field(None, max_length=300)
    tags: Optional[dict] = None
    weather_conditions: Optional[dict] = None


class ReportResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    user_id: str
    title: str
    description: str
    hazard_type: str
    severity_level: str
    latitude: float
    longitude: float
    location_name: Optional[str] = None
    status: str
    validation_status: str
    validated_by: Optional[str] = None
    validated_at: Optional[datetime] = None
    repost_count: int = 0
    view_count: int = 0
    forwarded_to_response_team: bool = False
    fake_report_flag: bool = False
    fake_probability_score: Optional[float] = None
    confidence_score: Optional[float] = None
    tags: Optional[str] = None
    weather_conditions: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    author: Optional[ReportAuthorResponse] = None
    media: List[ReportMediaResponse] = []


class ValidateReportRequest(BaseModel):
    validation_status: str = Field(..., description="verified | disputed | fake")
    severity_level: Optional[str] = None
    notes: Optional[str] = None


class ForwardReportRequest(BaseModel):
    response_team_id: str
    priority_level: Optional[str] = "normal"
    notes: Optional[str] = None


class ReportFeedQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    hazard_type: Optional[str] = None
    severity_level: Optional[str] = None
    status: Optional[str] = None
    validation_status: Optional[str] = None
    sort_by: str = Field(default="recent")
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    radius_km: Optional[float] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
