"""OceanWatch — Search Service (SQLite-compatible)"""

import logging
from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.report import Report
from app.utils.geo import bounding_box_from_center

logger = logging.getLogger("oceanwatch.search")


class SearchService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def search_reports(
        self, query_text: Optional[str] = None, hazard_type: Optional[str] = None,
        location: Optional[str] = None, severity_level: Optional[str] = None,
        validation_status: Optional[str] = None, date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None, latitude: Optional[float] = None,
        longitude: Optional[float] = None, radius_km: Optional[float] = None,
        page: int = 1, page_size: int = 20,
    ) -> Tuple[List[Report], int]:
        query = select(Report).options(selectinload(Report.media), selectinload(Report.author))
        conditions = []

        if query_text:
            pattern = f"%{query_text}%"
            conditions.append(or_(Report.title.ilike(pattern), Report.description.ilike(pattern),
                                  Report.location_name.ilike(pattern)))
        if hazard_type:
            conditions.append(Report.hazard_type == hazard_type)
        if severity_level:
            conditions.append(Report.severity_level == severity_level)
        if validation_status:
            conditions.append(Report.validation_status == validation_status)
        if location:
            conditions.append(Report.location_name.ilike(f"%{location}%"))
        if date_from:
            conditions.append(Report.created_at >= date_from)
        if date_to:
            conditions.append(Report.created_at <= date_to)
        if latitude is not None and longitude is not None and radius_km:
            min_lat, min_lon, max_lat, max_lon = bounding_box_from_center(latitude, longitude, radius_km)
            conditions.append(Report.latitude.between(min_lat, max_lat))
            conditions.append(Report.longitude.between(min_lon, max_lon))

        if conditions:
            query = query.where(and_(*conditions))

        count_q = select(func.count(Report.id))
        if conditions:
            count_q = count_q.where(and_(*conditions))
        total = (await self.db.execute(count_q)).scalar() or 0

        query = query.order_by(Report.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        return list(result.scalars().all()), total
