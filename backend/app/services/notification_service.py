"""Notification service handling persistence and real‑time delivery via Redis.
Assumes ORM models: Notification, User.
"""

from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..models.notification import Notification
from ..models.user import User
from ..websocket.redis_listener import publish


class NotificationService:
    @staticmethod
    async def create_and_deliver(
        db: Session,
        redis,
        user_id: UUID,
        type: str,
        title: str,
        body: str,
        data: dict | None = None,
    ) -> Notification:
        """Persist a notification and publish it to the user's Redis channel.
        Increments unread count in Redis under ``notif_unread:{user_id}``.
        """
        notif = Notification(
            user_id=user_id,
            type=type,
            title=title,
            body=body,
            data=data or {},
        )
        db.add(notif)
        db.commit()
        db.refresh(notif)
        # Publish payload
        payload = {
            "type": "notification",
            "data": {
                "id": str(notif.id),
                "type": notif.type,
                "title": notif.title,
                "body": notif.body,
                "data": notif.data,
                "created_at": notif.created_at.isoformat(),
                "is_read": notif.is_read,
            },
        }
        await publish(redis, f"user:{user_id}", payload)
        # Increment unread counter
        await redis.incr(f"notif_unread:{user_id}")
        return notif

    @staticmethod
    async def get_my_notifications(db: Session, user_id: UUID, unread_only: bool = False, page: int = 1, per_page: int = 50):
        query = db.query(Notification).filter(Notification.user_id == user_id)
        if unread_only:
            query = query.filter(Notification.is_read == False)
        total = query.count()
        items = (
            query.order_by(Notification.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )
        return {"items": items, "total": total, "page": page, "per_page": per_page}

    @staticmethod
    async def mark_read(db: Session, notification_id: UUID, user_id: UUID):
        notif = db.query(Notification).filter(Notification.id == notification_id, Notification.user_id == user_id).first()
        if not notif:
            raise HTTPException(status_code=404, detail="Notification not found")
        if not notif.is_read:
            notif.is_read = True
            db.commit()
            # Decrement Redis counter safely
            await redis.decr(f"notif_unread:{user_id}")
        return notif

    @staticmethod
    async def mark_all_read(db: Session, user_id: UUID):
        db.query(Notification).filter(Notification.user_id == user_id, Notification.is_read == False).update({Notification.is_read: True})
        db.commit()
        await redis.set(f"notif_unread:{user_id}", 0)

    @staticmethod
    async def get_unread_count(db: Session, redis, user_id: UUID) -> int:
        # Try Redis first
        try:
            val = await redis.get(f"notif_unread:{user_id}")
            if val is not None:
                return int(val)
        except Exception:
            pass
        # Fallback to DB count
        count = db.query(Notification).filter(Notification.user_id == user_id, Notification.is_read == False).count()
        # Refresh Redis cache
        await redis.set(f"notif_unread:{user_id}", count)
        return count
