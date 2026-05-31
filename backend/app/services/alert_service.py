"""OceanWatch — Alert Service (SQLite-compatible)"""

import json
import logging
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.models.audit import AuditLog
from app.realtime import ws_manager, WSEventType, create_ws_event

logger = logging.getLogger("oceanwatch.alerts")


class AlertService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_alert(
        self, issued_by, title: str, description: str, danger_level: str,
        target_region: str, instructions: Optional[str] = None,
        target_coordinates: Optional[dict] = None, affected_radius_km: Optional[float] = None,
        expires_at: Optional[datetime] = None, is_pinned: bool = False,
        multilingual_content: Optional[dict] = None, related_report_id=None,
    ) -> Alert:
        if danger_level in ("emergency", "catastrophic"):
            is_pinned = True

        alert = Alert(
            issued_by=str(issued_by), title=title, description=description,
            instructions=instructions, danger_level=danger_level,
            target_region=target_region,
            target_coordinates=json.dumps(target_coordinates) if target_coordinates else None,
            affected_radius_km=affected_radius_km, expires_at=expires_at,
            is_pinned=is_pinned,
            multilingual_content=json.dumps(multilingual_content) if multilingual_content else None,
            related_report_id=str(related_report_id) if related_report_id else None,
        )
        self.db.add(alert)

        audit = AuditLog(
            actor_id=str(issued_by), action="alert_issued",
            resource_type="alert", resource_id=alert.id,
            details=json.dumps({"danger_level": danger_level, "target_region": target_region}),
        )
        self.db.add(audit)
        await self.db.flush()
        await self.db.refresh(alert)

        event = create_ws_event(WSEventType.NEW_ALERT, {
            "id": str(alert.id), "title": alert.title,
            "danger_level": alert.danger_level, "target_region": alert.target_region,
            "is_pinned": alert.is_pinned,
        }, sender_id=str(issued_by))
        await ws_manager.broadcast(event)

        logger.info(f"Alert issued: {alert.id}")
        return alert

    async def get_alerts(
        self, page: int = 1, page_size: int = 20,
        status: Optional[str] = None, danger_level: Optional[str] = None,
    ) -> Tuple[List[Alert], int]:
        query = select(Alert)
        conditions = []
        if status:
            conditions.append(Alert.alert_status == status)
        if danger_level:
            conditions.append(Alert.danger_level == danger_level)
        if conditions:
            query = query.where(and_(*conditions))

        count_q = select(func.count(Alert.id))
        if conditions:
            count_q = count_q.where(and_(*conditions))
        total = (await self.db.execute(count_q)).scalar() or 0

        query = query.order_by(Alert.is_pinned.desc(), Alert.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        return list(result.scalars().all()), total
