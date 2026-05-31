"""OceanWatch — Heatmap Service (SQLite-compatible)"""

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report
from app.utils.geo import make_feature_collection, make_geojson_feature

logger = logging.getLogger("oceanwatch.heatmap")

SEVERITY_INTENSITY = {"low": 0.2, "moderate": 0.4, "high": 0.6, "critical": 0.8, "catastrophic": 1.0}


class HeatmapService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_heatmap_data(self, hazard_type: Optional[str] = None) -> Dict[str, Any]:
        query = select(Report).where(Report.status.not_in(["rejected", "archived"]))
        if hazard_type:
            query = query.where(Report.hazard_type == hazard_type)
        result = await self.db.execute(query)
        reports = result.scalars().all()

        features = []
        for r in reports:
            intensity = SEVERITY_INTENSITY.get(r.severity_level, 0.3)
            feature = make_geojson_feature(r.latitude, r.longitude, {
                "id": str(r.id), "title": r.title, "hazard_type": r.hazard_type,
                "severity_level": r.severity_level, "intensity": intensity,
                "validation_status": r.validation_status, "repost_count": r.repost_count,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            })
            features.append(feature)

        return {"type": "FeatureCollection", "features": features,
                "metadata": {"total_points": len(features), "hazard_type_filter": hazard_type}}

    async def get_danger_zones(self) -> List[Dict]:
        query = (
            select(Report.location_name, func.avg(Report.latitude).label("lat"),
                   func.avg(Report.longitude).label("lon"), func.count(Report.id).label("count"))
            .where(Report.status.not_in(["rejected", "archived"]))
            .group_by(Report.location_name).having(func.count(Report.id) >= 2)
            .order_by(func.count(Report.id).desc()).limit(20)
        )
        result = await self.db.execute(query)
        return [{"region": r.location_name or "Unknown", "latitude": float(r.lat),
                 "longitude": float(r.lon), "report_count": r.count,
                 "severity_score": min(1.0, r.count / 10)} for r in result.all()]

    async def get_trending_regions(self, limit: int = 10) -> List[Dict]:
        query = (
            select(Report.location_name, func.count(Report.id).label("count"),
                   func.max(Report.created_at).label("latest"))
            .where(Report.location_name.isnot(None))
            .group_by(Report.location_name)
            .order_by(func.count(Report.id).desc()).limit(limit)
        )
        result = await self.db.execute(query)
        return [{"region": r.location_name, "report_count": r.count,
                 "latest_report": r.latest.isoformat() if r.latest else None}
                for r in result.all()]
