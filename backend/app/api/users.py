"""
OceanWatch — User Management API Routes
"""

import math
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user, require_roles
from app.models.audit import AuditAction, AuditLog
from app.models.user import User, UserRole, VerificationStatus
from app.schemas.auth import UserResponse
from app.schemas.common import PaginatedResponse, PaginationMeta, ResponseEnvelope

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=PaginatedResponse)
async def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    role: Optional[str] = None,
    current_user: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    """List users (admin only)."""
    query = select(User)
    if role:
        query = query.where(User.role == UserRole(role))

    total = (await db.execute(
        select(func.count(User.id)).where(User.role == UserRole(role)) if role
        else select(func.count(User.id))
    )).scalar() or 0

    query = query.order_by(User.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    users = result.scalars().all()
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        data=[UserResponse.model_validate(u) for u in users],
        pagination=PaginationMeta(
            page=page, page_size=page_size, total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages, has_prev=page > 1,
        ),
    )


@router.patch("/{user_id}/suspend", response_model=ResponseEnvelope)
async def suspend_user(
    user_id: UUID,
    current_user: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    """Suspend a user account (admin only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.is_active = False
    user.verification_status = VerificationStatus.SUSPENDED

    audit = AuditLog(
        actor_id=current_user.id,
        action=AuditAction.USER_SUSPENDED,
        resource_type="user",
        resource_id=user_id,
    )
    db.add(audit)
    await db.flush()

    return ResponseEnvelope(success=True, message=f"User {user.username} suspended")


@router.patch("/{user_id}/activate", response_model=ResponseEnvelope)
async def activate_user(
    user_id: UUID,
    current_user: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    """Activate/verify a user account (admin only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.is_active = True
    user.verification_status = VerificationStatus.VERIFIED

    audit = AuditLog(
        actor_id=current_user.id,
        action=AuditAction.USER_ACTIVATED,
        resource_type="user",
        resource_id=user_id,
    )
    db.add(audit)
    await db.flush()

    return ResponseEnvelope(success=True, message=f"User {user.username} activated")


@router.patch("/me/preferences", response_model=ResponseEnvelope)
async def update_preferences(
    preferences: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update user preferences (theme, notifications, etc.)."""
    current_user.preferences = {**(current_user.preferences or {}), **preferences}
    await db.flush()
    return ResponseEnvelope(success=True, message="Preferences updated", data=current_user.preferences)
