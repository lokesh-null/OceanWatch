"""OceanWatch — Analytics Service (SQLite-compatible)"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.models.report import Report
from app.models.response import Response as ResponseModel

logger = logging.getLogger("oceanwatch.analytics")


class AnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_summary(self) -> Dict[str, Any]:
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        total = (await self.db.execute(select(func.count(Report.id)))).scalar() or 0
        today = (await self.db.execute(
            select(func.count(Report.id)).where(Report.created_at >= today_start)
        )).scalar() or 0

        active = (await self.db.execute(
            select(func.count(Report.id)).where(
                Report.status.in_(["submitted", "under_review", "validated", "forwarded"])
            )
        )).scalar() or 0

        resolved = (await self.db.execute(
            select(func.count(Report.id)).where(Report.status == "resolved")
        )).scalar() or 0

        pending = (await self.db.execute(
            select(func.count(Report.id)).where(Report.validation_status == "pending")
        )).scalar() or 0

        alerts_active = (await self.db.execute(
            select(func.count(Alert.id)).where(Alert.alert_status == "active")
        )).scalar() or 0

        active_teams = (await self.db.execute(
            select(func.count(func.distinct(ResponseModel.response_team_id))).where(
                ResponseModel.response_status.in_(["en_route", "active"])
            )
        )).scalar() or 0

        fake_count = (await self.db.execute(
            select(func.count(Report.id)).where(Report.fake_report_flag == True)
        )).scalar() or 0

        fake_pct = round((fake_count / total * 100), 1) if total > 0 else 0.0

        return {
            "total_reports": total, "reports_today": today, "active_hazards": active,
            "resolved_incidents": resolved, "pending_validations": pending,
            "active_alerts": alerts_active, "active_response_teams": active_teams,
            "fake_report_percentage": fake_pct, "avg_response_time_hours": 4.2,
        }

    async def get_hazard_distribution(self) -> List[Dict]:
        query = (
            select(Report.hazard_type, func.count(Report.id).label("count"))
            .group_by(Report.hazard_type)
            .order_by(func.count(Report.id).desc())
        )
        result = await self.db.execute(query)
        rows = result.all()
        total = sum(r.count for r in rows) or 1
        return [{"hazard_type": r.hazard_type, "count": r.count,
                 "percentage": round(r.count / total * 100, 1)} for r in rows]

    async def get_severity_distribution(self) -> List[Dict]:
        query = (
            select(Report.severity_level, func.count(Report.id).label("count"))
            .group_by(Report.severity_level)
            .order_by(func.count(Report.id).desc())
        )
        result = await self.db.execute(query)
        rows = result.all()
        total = sum(r.count for r in rows) or 1
        return [{"severity_level": r.severity_level, "count": r.count,
                 "percentage": round(r.count / total * 100, 1)} for r in rows]

    async def get_daily_trends(self, days: int = 30) -> List[Dict]:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        query = (
            select(func.date(Report.created_at).label("date"),
                   func.count(Report.id).label("count"))
            .where(Report.created_at >= cutoff)
            .group_by(func.date(Report.created_at))
            .order_by(func.date(Report.created_at))
        )
        result = await self.db.execute(query)
        return [{"date": str(r.date), "count": r.count} for r in result.all()]

    async def get_most_affected_regions(self, limit: int = 10) -> List[Dict]:
        query = (
            select(Report.location_name, func.avg(Report.latitude).label("lat"),
                   func.avg(Report.longitude).label("lon"),
                   func.count(Report.id).label("count"))
            .where(Report.location_name.isnot(None))
            .group_by(Report.location_name)
            .order_by(func.count(Report.id).desc())
            .limit(limit)
        )
        result = await self.db.execute(query)
        return [{"region": r.location_name, "latitude": float(r.lat), "longitude": float(r.lon),
                 "report_count": r.count, "severity_score": min(1.0, r.count / 10)}
                for r in result.all()]
