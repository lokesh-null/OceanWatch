"""
OceanWatch — Notifications API Routes
"""

import math
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.common import PaginatedResponse, PaginationMeta, ResponseEnvelope
from app.schemas.notification import MarkReadRequest, NotificationResponse
from app.services.notification_service import NotificationQueryService

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=PaginatedResponse)
async def get_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    unread_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user notifications."""
    service = NotificationQueryService(db)
    notifications, total = await service.get_notifications(
        user_id=current_user.id, page=page, page_size=page_size,
        unread_only=unread_only,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        data=[NotificationResponse.model_validate(n) for n in notifications],
        pagination=PaginationMeta(
            page=page, page_size=page_size, total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages, has_prev=page > 1,
        ),
    )


@router.patch("/read", response_model=ResponseEnvelope)
async def mark_read(
    payload: MarkReadRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark notifications as read."""
    service = NotificationQueryService(db)
    await service.mark_read(current_user.id, payload.notification_ids)
    return ResponseEnvelope(success=True, message="Notifications marked as read")


@router.get("/unread-count", response_model=ResponseEnvelope)
async def unread_count(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get unread notification count."""
    service = NotificationQueryService(db)
    count = await service.get_unread_count(current_user.id)
    return ResponseEnvelope(success=True, data={"unread_count": count})
