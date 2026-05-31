"""OceanWatch — Response Service (SQLite-compatible)"""

import json
import logging
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog
from app.models.notification import NotificationType
from app.models.report import Report
from app.models.response import Response as ResponseModel
from app.notifications.engine import create_notification
from app.realtime import ws_manager, WSEventType, create_ws_event

logger = logging.getLogger("oceanwatch.responses")


class ResponseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_responses(
        self, team_id=None, status: Optional[str] = None,
        page: int = 1, page_size: int = 20,
    ) -> Tuple[List[ResponseModel], int]:
        query = select(ResponseModel)
        conditions = []
        if team_id:
            conditions.append(ResponseModel.response_team_id == str(team_id))
        if status:
            conditions.append(ResponseModel.response_status == status)
        if conditions:
            query = query.where(and_(*conditions))

        count_q = select(func.count(ResponseModel.id))
        if conditions:
            count_q = count_q.where(and_(*conditions))
        total = (await self.db.execute(count_q)).scalar() or 0

        query = query.order_by(ResponseModel.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        return list(result.scalars().all()), total

    async def update_response(
        self, response_id, team_id, response_status: str,
        notes: Optional[str] = None, resolution_summary: Optional[str] = None,
        field_updates: Optional[dict] = None,
    ) -> ResponseModel:
        result = await self.db.execute(
            select(ResponseModel).where(ResponseModel.id == str(response_id))
        )
        response = result.scalar_one_or_none()
        if not response:
            raise ValueError("Response not found")
        if response.response_team_id != str(team_id):
            raise ValueError("Not authorized to update this response")

        response.response_status = response_status
        if notes:
            response.notes = notes
        if resolution_summary:
            response.resolution_summary = resolution_summary
        if field_updates:
            response.field_updates = json.dumps(field_updates)

        if response_status == "received":
            response.acknowledged_at = datetime.now(timezone.utc)
        elif response_status == "resolved":
            response.resolved_at = datetime.now(timezone.utc)
            report_result = await self.db.execute(
                select(Report).where(Report.id == response.report_id)
            )
            report = report_result.scalar_one_or_none()
            if report:
                report.status = "resolved"

            audit = AuditLog(
                actor_id=str(team_id), action="response_resolved",
                resource_type="response", resource_id=str(response_id),
                details=json.dumps({"resolution_summary": resolution_summary}),
            )
            self.db.add(audit)

        await create_notification(
            self.db, response.assigned_by, NotificationType.RESPONSE_UPDATE,
            f"Response status: {response_status}",
            f"Response team updated status to {response_status}",
            reference_id=response.report_id, reference_type="report",
        )

        await self.db.flush()

        event = create_ws_event(WSEventType.RESPONSE_UPDATE, {
            "response_id": str(response_id),
            "report_id": str(response.report_id),
            "status": response_status,
        }, sender_id=str(team_id))
        await ws_manager.broadcast(event)

        return response
