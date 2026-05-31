"""OceanWatch — Notification Query Service"""

from typing import List, Optional, Tuple

from sqlalchemy import and_, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification


class NotificationQueryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_notifications(
        self, user_id: str, page: int = 1, page_size: int = 20,
        unread_only: bool = False,
    ) -> Tuple[List[Notification], int]:
        conditions = [Notification.user_id == str(user_id)]
        if unread_only:
            conditions.append(Notification.is_read == False)

        count_q = select(func.count(Notification.id)).where(and_(*conditions))
        total = (await self.db.execute(count_q)).scalar() or 0

        query = (select(Notification).where(and_(*conditions))
                 .order_by(Notification.created_at.desc())
                 .offset((page - 1) * page_size).limit(page_size))
        result = await self.db.execute(query)
        return list(result.scalars().all()), total

    async def mark_read(self, user_id: str, notification_ids: List[str]):
        await self.db.execute(
            update(Notification)
            .where(and_(Notification.user_id == str(user_id),
                        Notification.id.in_(notification_ids)))
            .values(is_read=True)
        )
        await self.db.flush()

    async def get_unread_count(self, user_id: str) -> int:
        result = await self.db.execute(
            select(func.count(Notification.id)).where(
                and_(Notification.user_id == str(user_id), Notification.is_read == False)
            )
        )
        return result.scalar() or 0
