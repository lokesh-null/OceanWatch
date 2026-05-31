"""
OceanWatch — Role-Based Access Control

Decorators and dependencies for enforcing permissions.
"""

from functools import wraps
from typing import List

from fastapi import Depends, HTTPException, status

from app.models.user import UserRole


def require_roles(allowed_roles: List[UserRole]):
    """
    Dependency factory that restricts access to specific roles.

    Usage:
        @router.get("/admin", dependencies=[Depends(require_roles([UserRole.ADMIN]))])
    """
    def role_checker(current_user=Depends(get_current_user_dependency)):
        if current_user.role not in [r.value for r in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}",
            )
        return current_user
    return role_checker


def require_authority(current_user=None):
    """Check that the current user is an authority."""
    if current_user and current_user.role != UserRole.AUTHORITY.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only authorities can perform this action",
        )
    return current_user


def require_response_team(current_user=None):
    """Check that the current user is a response team member."""
    if current_user and current_user.role != UserRole.RESPONSE_TEAM.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only response teams can perform this action",
        )
    return current_user


def require_admin(current_user=None):
    """Check that the current user is an admin."""
    if current_user and current_user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this action",
        )
    return current_user


# Placeholder — actual dependency is in middleware/auth_middleware.py
def get_current_user_dependency():
    """Placeholder. Real implementation in auth_middleware."""
    pass
