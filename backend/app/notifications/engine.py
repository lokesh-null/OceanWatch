"""OceanWatch — Notification Engine (SQLite-compatible)"""

import logging
from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification, NotificationType
from app.realtime import ws_manager, WSEventType, create_ws_event

logger = logging.getLogger("oceanwatch.notifications")


async def create_notification(
    db: AsyncSession,
    user_id,
    notification_type: NotificationType,
    title: str,
    message: str,
    reference_id=None,
    reference_type: Optional[str] = None,
) -> Notification:
    notification = Notification(
        user_id=str(user_id),
        type=notification_type.value if hasattr(notification_type, 'value') else str(notification_type),
        title=title,
        message=message,
        reference_id=str(reference_id) if reference_id else None,
        reference_type=reference_type,
    )
    db.add(notification)
    await db.flush()

    event = create_ws_event(
        WSEventType.NOTIFICATION,
        {
            "id": str(notification.id),
            "type": notification.type,
            "title": title,
            "message": message,
            "reference_id": str(reference_id) if reference_id else None,
        },
    )
    await ws_manager.send_personal(str(user_id), event)
    logger.info(f"Notification sent to user={user_id}: {title}")
    return notification


async def bulk_notify(db, user_ids, notification_type, title, message, reference_id=None, reference_type=None):
    for uid in user_ids:
        await create_notification(db, uid, notification_type, title, message, reference_id, reference_type)
