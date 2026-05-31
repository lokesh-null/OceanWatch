"""
OceanWatch — Precautions API Routes
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.precaution import Precaution
from app.models.report import HazardType
from app.schemas.common import ResponseEnvelope
from app.schemas.precaution import PrecautionResponse

router = APIRouter(prefix="/precautions", tags=["Precautions"])


@router.get("", response_model=ResponseEnvelope)
async def get_precautions(
    hazard_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get safety precautions, optionally filtered by hazard type."""
    query = select(Precaution)
    if hazard_type:
        query = query.where(Precaution.hazard_type == HazardType(hazard_type))
    query = query.order_by(Precaution.hazard_type)

    result = await db.execute(query)
    precautions = result.scalars().all()

    return ResponseEnvelope(
        success=True,
        data=[PrecautionResponse.model_validate(p).model_dump(mode="json") for p in precautions],
    )
