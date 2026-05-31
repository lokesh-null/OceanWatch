"""
OceanWatch — Alerts API Routes
"""

import math
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user, require_roles
from app.models.user import User
from app.schemas.alert import AlertResponse, CreateAlertRequest
from app.schemas.common import PaginatedResponse, PaginationMeta, ResponseEnvelope
from app.services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=PaginatedResponse)
async def get_alerts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    alert_status: Optional[str] = Query(None, alias="status"),
    danger_level: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get paginated alerts."""
    service = AlertService(db)
    alerts, total = await service.get_alerts(
        page=page, page_size=page_size,
        status=alert_status, danger_level=danger_level,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        data=[AlertResponse.model_validate(a) for a in alerts],
        pagination=PaginationMeta(
            page=page, page_size=page_size, total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages, has_prev=page > 1,
        ),
    )


@router.post("", response_model=ResponseEnvelope, status_code=status.HTTP_201_CREATED)
async def create_alert(
    payload: CreateAlertRequest,
    current_user: User = Depends(require_roles("authority", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """Issue a new alert (authority only)."""
    service = AlertService(db)
    alert = await service.create_alert(
        issued_by=current_user.id,
        title=payload.title,
        description=payload.description,
        danger_level=payload.danger_level,
        target_region=payload.target_region,
        instructions=payload.instructions,
        target_coordinates=payload.target_coordinates,
        affected_radius_km=payload.affected_radius_km,
        expires_at=payload.expires_at,
        is_pinned=payload.is_pinned,
        multilingual_content=payload.multilingual_content,
        related_report_id=payload.related_report_id,
    )
    return ResponseEnvelope(
        success=True,
        message="Alert issued successfully",
        data=AlertResponse.model_validate(alert).model_dump(mode="json"),
    )
