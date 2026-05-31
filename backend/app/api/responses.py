"""
OceanWatch — Responses API Routes
"""

import math
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user, require_roles
from app.models.user import User
from app.schemas.common import PaginatedResponse, PaginationMeta, ResponseEnvelope
from app.schemas.response import ResponseItemResponse, UpdateResponseRequest
from app.services.response_service import ResponseService

router = APIRouter(prefix="/responses", tags=["Responses"])


@router.get("", response_model=PaginatedResponse)
async def get_responses(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    response_status: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get responses for the current user's team."""
    service = ResponseService(db)
    team_id = current_user.id if current_user.role.value == "response_team" else None
    responses, total = await service.get_responses(
        team_id=team_id, status=response_status,
        page=page, page_size=page_size,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        data=[ResponseItemResponse.model_validate(r) for r in responses],
        pagination=PaginationMeta(
            page=page, page_size=page_size, total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages, has_prev=page > 1,
        ),
    )


@router.patch("/{response_id}", response_model=ResponseEnvelope)
async def update_response(
    response_id: UUID,
    payload: UpdateResponseRequest,
    current_user: User = Depends(require_roles("response_team", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """Update response status (response team only)."""
    service = ResponseService(db)
    try:
        response = await service.update_response(
            response_id=response_id,
            team_id=current_user.id,
            response_status=payload.response_status,
            notes=payload.notes,
            resolution_summary=payload.resolution_summary,
            field_updates=payload.field_updates,
        )
        return ResponseEnvelope(
            success=True,
            message=f"Response updated to {payload.response_status}",
            data=ResponseItemResponse.model_validate(response).model_dump(mode="json"),
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
