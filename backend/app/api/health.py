"""
OceanWatch — Health Check API
"""

from datetime import datetime, timezone

from fastapi import APIRouter

from app.config.settings import get_settings
from app.schemas.common import HealthResponse

settings = get_settings()
router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """System health check endpoint."""
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        database="connected",
        redis="connected",
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/")
async def root():
    """API root — welcome message."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "Crowdsourced Ocean Hazard Reporting Platform API",
        "docs": "/docs",
        "health": "/health",
    }
