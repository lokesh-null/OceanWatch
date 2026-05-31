"""
OceanWatch — Reports API Routes
"""

import math
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user, get_optional_user, require_roles
from app.models.user import User
from app.schemas.common import PaginatedResponse, PaginationMeta, ResponseEnvelope
from app.schemas.report import (
    CreateReportRequest,
    ForwardReportRequest,
    ReportResponse,
    ValidateReportRequest,
)
from app.services.media_service import media_service
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("", response_model=PaginatedResponse)
async def get_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    hazard_type: Optional[str] = None,
    severity_level: Optional[str] = None,
    report_status: Optional[str] = Query(None, alias="status"),
    validation_status: Optional[str] = None,
    sort_by: str = Query("recent"),
    db: AsyncSession = Depends(get_db),
):
    """Get paginated report feed with filtering and sorting."""
    service = ReportService(db)
    reports, total = await service.get_feed(
        page=page, page_size=page_size,
        hazard_type=hazard_type, severity_level=severity_level,
        status=report_status, validation_status=validation_status,
        sort_by=sort_by,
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


@router.post("", response_model=ResponseEnvelope, status_code=status.HTTP_201_CREATED)
async def create_report(
    payload: CreateReportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a new hazard report."""
    service = ReportService(db)
    report = await service.create_report(
        user_id=current_user.id,
        title=payload.title,
        description=payload.description,
        hazard_type=payload.hazard_type,
        severity_level=payload.severity_level,
        latitude=payload.latitude,
        longitude=payload.longitude,
        location_name=payload.location_name,
        tags=payload.tags,
        weather_conditions=payload.weather_conditions,
    )
    return ResponseEnvelope(
        success=True,
        message="Report submitted successfully",
        data=ReportResponse.model_validate(report).model_dump(mode="json"),
    )


@router.post("/{report_id}/media", response_model=ResponseEnvelope)
async def upload_report_media(
    report_id: UUID,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload media files for a report."""
    uploaded = []
    for file in files:
        result = await media_service.upload_file(file, subfolder=f"reports/{report_id}")
        uploaded.append(result)
    return ResponseEnvelope(success=True, message=f"{len(uploaded)} files uploaded", data=uploaded)


@router.get("/{report_id}", response_model=ResponseEnvelope)
async def get_report(report_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get a single report by ID."""
    service = ReportService(db)
    report = await service.get_report(report_id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    return ResponseEnvelope(
        success=True,
        data=ReportResponse.model_validate(report).model_dump(mode="json"),
    )


@router.patch("/{report_id}/validate", response_model=ResponseEnvelope)
async def validate_report(
    report_id: UUID,
    payload: ValidateReportRequest,
    current_user: User = Depends(require_roles("authority", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """Validate a report (authority only)."""
    service = ReportService(db)
    try:
        report = await service.validate_report(
            report_id=report_id,
            authority_id=current_user.id,
            validation_status=payload.validation_status,
            severity_level=payload.severity_level,
            notes=payload.notes,
        )
        return ResponseEnvelope(
            success=True,
            message=f"Report {payload.validation_status}",
            data=ReportResponse.model_validate(report).model_dump(mode="json"),
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{report_id}/fake", response_model=ResponseEnvelope)
async def flag_fake(
    report_id: UUID,
    current_user: User = Depends(require_roles("authority", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """Flag a report as fake."""
    service = ReportService(db)
    try:
        report = await service.flag_fake(report_id, current_user.id)
        return ResponseEnvelope(success=True, message="Report flagged as fake")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{report_id}/repost", response_model=ResponseEnvelope)
async def repost_report(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Repost a report (amplification)."""
    service = ReportService(db)
    try:
        repost = await service.repost(report_id, current_user.id)
        return ResponseEnvelope(success=True, message="Report reposted")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{report_id}/forward", response_model=ResponseEnvelope)
async def forward_report(
    report_id: UUID,
    payload: ForwardReportRequest,
    current_user: User = Depends(require_roles("authority", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """Forward a report to a response team."""
    service = ReportService(db)
    try:
        response = await service.forward_to_response_team(
            report_id=report_id,
            authority_id=current_user.id,
            response_team_id=payload.response_team_id,
            priority_level=payload.priority_level,
            notes=payload.notes,
        )
        return ResponseEnvelope(success=True, message="Report forwarded to response team")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
