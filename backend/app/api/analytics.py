"""
OceanWatch — Analytics API Routes
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user, require_roles
from app.models.user import User
from app.schemas.common import ResponseEnvelope
from app.services.analytics_service import AnalyticsService
from app.services.heatmap_service import HeatmapService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=ResponseEnvelope)
async def get_dashboard(
    current_user: User = Depends(require_roles("authority", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """Get analytics dashboard summary."""
    service = AnalyticsService(db)
    summary = await service.get_dashboard_summary()
    hazard_dist = await service.get_hazard_distribution()
    severity_dist = await service.get_severity_distribution()
    regions = await service.get_most_affected_regions()
    trends = await service.get_daily_trends()

    return ResponseEnvelope(
        success=True,
        data={
            "summary": summary,
            "hazard_distribution": hazard_dist,
            "severity_distribution": severity_dist,
            "most_affected_regions": regions,
            "daily_trends": trends,
        },
    )


@router.get("/heatmap", response_model=ResponseEnvelope)
async def get_heatmap(
    hazard_type: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get GeoJSON heatmap data."""
    service = HeatmapService(db)
    data = await service.get_heatmap_data(hazard_type=hazard_type)
    return ResponseEnvelope(success=True, data=data)


@router.get("/trends", response_model=ResponseEnvelope)
async def get_trends(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get daily report trends."""
    service = AnalyticsService(db)
    trends = await service.get_daily_trends(days=days)
    return ResponseEnvelope(
        success=True,
        data={"trends": trends, "period": f"{days}_days", "total": sum(t["count"] for t in trends)},
    )


@router.get("/danger-zones", response_model=ResponseEnvelope)
async def get_danger_zones(db: AsyncSession = Depends(get_db)):
    """Get high-density hazard zones."""
    service = HeatmapService(db)
    zones = await service.get_danger_zones()
    return ResponseEnvelope(success=True, data=zones)


@router.get("/trending-regions", response_model=ResponseEnvelope)
async def get_trending_regions(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get trending coastal regions."""
    service = HeatmapService(db)
    regions = await service.get_trending_regions(limit=limit)
    return ResponseEnvelope(success=True, data=regions)
