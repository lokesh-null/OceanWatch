"""OceanWatch — Analytics Schemas"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_reports: int
    reports_today: int
    active_hazards: int
    resolved_incidents: int
    pending_validations: int
    active_alerts: int
    active_response_teams: int
    fake_report_percentage: float
    avg_response_time_hours: float


class HazardDistribution(BaseModel):
    hazard_type: str
    count: int
    percentage: float


class SeverityDistribution(BaseModel):
    severity_level: str
    count: int
    percentage: float


class RegionStat(BaseModel):
    region: str
    latitude: float
    longitude: float
    report_count: int
    severity_score: float


class TrendDataPoint(BaseModel):
    date: str
    count: int
    hazard_type: Optional[str] = None


class AnalyticsDashboardResponse(BaseModel):
    summary: DashboardSummary
    hazard_distribution: List[HazardDistribution]
    severity_distribution: List[SeverityDistribution]
    most_affected_regions: List[RegionStat]
    daily_trends: List[TrendDataPoint]


class HeatmapPoint(BaseModel):
    latitude: float
    longitude: float
    intensity: float
    hazard_type: str
    report_count: int


class HeatmapResponse(BaseModel):
    type: str = "FeatureCollection"
    features: List[Dict[str, Any]]
    metadata: Dict[str, Any]


class TrendResponse(BaseModel):
    trends: List[TrendDataPoint]
    period: str
    total: int
