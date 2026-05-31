"""
OceanWatch — Report Service

Business logic for hazard report CRUD, validation, forwarding.
Uses string comparisons for SQLite compatibility.
"""

import json
import logging
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.audit import AuditLog
from app.models.notification import NotificationType
from app.models.report import Report, ReportMedia, Repost
from app.models.response import Response as ResponseModel
from app.models.user import User
from app.notifications.engine import create_notification
from app.realtime import ws_manager, WSEventType, create_ws_event
from app.utils.profanity import check_profanity, sanitize_input

logger = logging.getLogger("oceanwatch.reports")


class ReportService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_report(
        self,
        user_id: str,
        title: str,
        description: str,
        hazard_type: str,
        severity_level: str,
        latitude: float,
        longitude: float,
        location_name: Optional[str] = None,
        tags: Optional[dict] = None,
        weather_conditions: Optional[dict] = None,
        media_urls: Optional[List[dict]] = None,
    ) -> Report:
        """Create a new hazard report with validation pipeline."""
        title = sanitize_input(title)
        description = sanitize_input(description)
        has_profanity, flagged = check_profanity(f"{title} {description}")

        report = Report(
            user_id=str(user_id),
            title=title,
            description=description,
            hazard_type=hazard_type,
            severity_level=severity_level,
            latitude=latitude,
            longitude=longitude,
            location_name=location_name,
            tags=json.dumps(tags) if tags else None,
            weather_conditions=json.dumps(weather_conditions) if weather_conditions else None,
        )

        if has_profanity:
            report.fake_report_flag = True
            report.fake_probability_score = 0.6

        self.db.add(report)
        await self.db.flush()

        # Add media
        if media_urls:
            for m in media_urls:
                media = ReportMedia(
                    report_id=report.id,
                    media_url=m["url"],
                    media_type=m.get("type", "image"),
                    thumbnail_url=m.get("thumbnail_url"),
                )
                self.db.add(media)

        # Update user report count
        user_result = await self.db.execute(select(User).where(User.id == str(user_id)))
        user = user_result.scalar_one_or_none()
        if user:
            user.total_reports += 1

        await self.db.flush()
        await self.db.refresh(report)

        # Real-time broadcast
        event = create_ws_event(WSEventType.NEW_REPORT, {
            "id": str(report.id),
            "title": report.title,
            "hazard_type": report.hazard_type,
            "severity_level": report.severity_level,
            "latitude": report.latitude,
            "longitude": report.longitude,
            "location_name": report.location_name,
            "author": user.username if user else None,
        }, sender_id=str(user_id))
        await ws_manager.broadcast(event)

        logger.info(f"Report created: {report.id} by user={user_id}")
        return report

    async def get_report(self, report_id) -> Optional[Report]:
        """Get a single report with relationships."""
        result = await self.db.execute(
            select(Report)
            .options(selectinload(Report.media), selectinload(Report.author))
            .where(Report.id == str(report_id))
        )
        report = result.scalar_one_or_none()
        if report:
            report.view_count += 1
            await self.db.flush()
        return report

    async def get_feed(
        self,
        page: int = 1,
        page_size: int = 20,
        hazard_type: Optional[str] = None,
        severity_level: Optional[str] = None,
        status: Optional[str] = None,
        validation_status: Optional[str] = None,
        sort_by: str = "recent",
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius_km: Optional[float] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
    ) -> Tuple[List[Report], int]:
        """Get paginated report feed with filtering and sorting."""
        query = select(Report).options(
            selectinload(Report.media),
            selectinload(Report.author),
        )

        conditions = []
        if hazard_type:
            conditions.append(Report.hazard_type == hazard_type)
        if severity_level:
            conditions.append(Report.severity_level == severity_level)
        if status:
            conditions.append(Report.status == status)
        if validation_status:
            conditions.append(Report.validation_status == validation_status)
        if date_from:
            conditions.append(Report.created_at >= date_from)
        if date_to:
            conditions.append(Report.created_at <= date_to)

        if conditions:
            query = query.where(and_(*conditions))

        count_q = select(func.count(Report.id))
        if conditions:
            count_q = count_q.where(and_(*conditions))
        total_result = await self.db.execute(count_q)
        total = total_result.scalar() or 0

        if sort_by == "trending":
            query = query.order_by(Report.repost_count.desc(), Report.created_at.desc())
        elif sort_by == "severity":
            query = query.order_by(Report.severity_level.desc(), Report.created_at.desc())
        else:
            query = query.order_by(Report.created_at.desc())

        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        result = await self.db.execute(query)
        reports = list(result.scalars().all())
        return reports, total

    async def validate_report(
        self,
        report_id,
        authority_id,
        validation_status: str,
        severity_level: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Report:
        """Authority validates a report."""
        result = await self.db.execute(select(Report).where(Report.id == str(report_id)))
        report = result.scalar_one_or_none()
        if not report:
            raise ValueError("Report not found")

        report.validation_status = validation_status
        report.validated_by = str(authority_id)
        report.validated_at = datetime.now(timezone.utc)
        report.status = "validated"

        if severity_level:
            report.severity_level = severity_level

        if validation_status == "fake":
            report.fake_report_flag = True
            report.status = "rejected"
            author = await self.db.execute(select(User).where(User.id == report.user_id))
            author_user = author.scalar_one_or_none()
            if author_user:
                author_user.fake_reports += 1
                author_user.reputation_score = max(0, author_user.reputation_score - 5)

        if validation_status == "verified":
            author = await self.db.execute(select(User).where(User.id == report.user_id))
            author_user = author.scalar_one_or_none()
            if author_user:
                author_user.verified_reports += 1
                author_user.reputation_score = min(100, author_user.reputation_score + 2)

        # Audit log
        audit = AuditLog(
            actor_id=str(authority_id),
            action="report_validated" if validation_status != "fake" else "report_flagged_fake",
            resource_type="report",
            resource_id=str(report_id),
            details=json.dumps({"validation_status": validation_status, "notes": notes}),
        )
        self.db.add(audit)

        # Notify report author
        await create_notification(
            self.db, report.user_id, NotificationType.VALIDATION_UPDATE,
            f"Report {validation_status}",
            f'Your report "{report.title}" has been {validation_status} by an authority.',
            reference_id=str(report_id), reference_type="report",
        )

        await self.db.flush()

        event = create_ws_event(WSEventType.REPORT_VALIDATED, {
            "report_id": str(report_id),
            "validation_status": validation_status,
            "severity_level": report.severity_level,
        }, sender_id=str(authority_id))
        await ws_manager.broadcast(event)

        return report

    async def flag_fake(self, report_id, authority_id) -> Report:
        return await self.validate_report(report_id, authority_id, "fake")

    async def repost(self, report_id, user_id) -> Repost:
        """Repost a report."""
        existing = await self.db.execute(
            select(Repost).where(
                and_(Repost.user_id == str(user_id), Repost.report_id == str(report_id))
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError("Already reposted")

        repost = Repost(user_id=str(user_id), report_id=str(report_id))
        self.db.add(repost)

        result = await self.db.execute(select(Report).where(Report.id == str(report_id)))
        report = result.scalar_one_or_none()
        if report:
            report.repost_count += 1

        await self.db.flush()

        event = create_ws_event(WSEventType.REPOST, {
            "report_id": str(report_id),
            "repost_count": report.repost_count if report else 0,
        }, sender_id=str(user_id))
        await ws_manager.broadcast(event)

        return repost

    async def forward_to_response_team(
        self,
        report_id,
        authority_id,
        response_team_id,
        priority_level: str = "normal",
        notes: Optional[str] = None,
    ) -> ResponseModel:
        """Forward a report to a response team."""
        result = await self.db.execute(select(Report).where(Report.id == str(report_id)))
        report = result.scalar_one_or_none()
        if not report:
            raise ValueError("Report not found")

        report.forwarded_to_response_team = True
        report.status = "forwarded"

        response = ResponseModel(
            report_id=str(report_id),
            response_team_id=str(response_team_id),
            assigned_by=str(authority_id),
            priority_level=priority_level,
            notes=notes,
        )
        self.db.add(response)

        audit = AuditLog(
            actor_id=str(authority_id),
            action="report_forwarded",
            resource_type="report",
            resource_id=str(report_id),
            details=json.dumps({"response_team_id": str(response_team_id)}),
        )
        self.db.add(audit)

        await create_notification(
            self.db, str(response_team_id), NotificationType.FORWARDED_REPORT,
            "New Incident Assignment",
            f'You have been assigned to respond to: "{report.title}"',
            reference_id=str(report_id), reference_type="report",
        )

        await self.db.flush()

        event = create_ws_event(WSEventType.REPORT_FORWARDED, {
            "report_id": str(report_id),
            "response_team_id": str(response_team_id),
        }, sender_id=str(authority_id))
        await ws_manager.broadcast_to_room("response_teams", event)

        return response
