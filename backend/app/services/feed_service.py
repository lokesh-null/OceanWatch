"""OceanWatch — Feed Service (SQLite-compatible)"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.report import Report

logger = logging.getLogger("oceanwatch.feed")

WEIGHTS = {"recency": 0.30, "severity": 0.25, "validation": 0.20, "engagement": 0.15, "proximity": 0.10}
SEVERITY_SCORES = {"low": 0.1, "moderate": 0.3, "high": 0.6, "critical": 0.85, "catastrophic": 1.0}


class FeedService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _compute_feed_score(self, report: Report, user_lat=None, user_lon=None) -> float:
        now = datetime.now(timezone.utc)
        created = report.created_at
        if created and created.tzinfo is None:
            from datetime import timezone as tz
            created = created.replace(tzinfo=tz.utc)
        age_hours = max(1, (now - created).total_seconds() / 3600) if created else 1
        recency = max(0, 1 - (age_hours / 48))
        severity = SEVERITY_SCORES.get(report.severity_level, 0.3)
        validation = 1.0 if report.validation_status == "verified" else 0.3
        engagement = min(1.0, report.repost_count / 50) if report.repost_count else 0
        score = (WEIGHTS["recency"] * recency + WEIGHTS["severity"] * severity +
                 WEIGHTS["validation"] * validation + WEIGHTS["engagement"] * engagement)
        return round(score, 4)

    async def get_ranked_feed(self, page=1, page_size=20, user_lat=None, user_lon=None) -> List[Dict]:
        query = (select(Report).options(selectinload(Report.media), selectinload(Report.author))
                 .where(Report.status != "rejected").order_by(Report.created_at.desc()).limit(100))
        result = await self.db.execute(query)
        reports = list(result.scalars().all())
        scored = [(self._compute_feed_score(r, user_lat, user_lon), r) for r in reports]
        scored.sort(key=lambda x: x[0], reverse=True)
        start = (page - 1) * page_size
        return [{"report": r, "feed_score": s} for s, r in scored[start:start + page_size]]

    async def get_trending_reports(self, limit: int = 10) -> List[Report]:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=72)
        query = (select(Report).options(selectinload(Report.media), selectinload(Report.author))
                 .where(and_(Report.created_at >= cutoff, Report.status != "rejected"))
                 .order_by(Report.repost_count.desc()).limit(limit))
        result = await self.db.execute(query)
        return list(result.scalars().all())
