"""
OceanWatch — Search API Routes
"""

import math
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.common import PaginatedResponse, PaginationMeta
from app.schemas.report import ReportResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/reports", response_model=PaginatedResponse)
async def search_reports(
    q: Optional[str] = Query(None, description="Text search query"),
    hazard_type: Optional[str] = None,
    location: Optional[str] = None,
    severity_level: Optional[str] = None,
    validation_status: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    radius_km: Optional[float] = Query(None, description="Search radius in km"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Advanced search with text, geo, and filter support."""
    service = SearchService(db)
    reports, total = await service.search_reports(
        query_text=q, hazard_type=hazard_type, location=location,
        severity_level=severity_level, validation_status=validation_status,
        date_from=date_from, date_to=date_to,
        latitude=latitude, longitude=longitude, radius_km=radius_km,
        page=page, page_size=page_size,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        data=[ReportResponse.model_validate(r) for r in reports],
        pagination=PaginationMeta(
            page=page, page_size=page_size, total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages, has_prev=page > 1,
        ),
    )
