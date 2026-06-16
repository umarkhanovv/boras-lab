from fastapi import APIRouter, Depends
from uuid import UUID
from ..deps.auth import get_current_user
from ..deps.db import get_db          # ← add this
from ..deps.redis import get_redis
from ...services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/", response_model=dict)
async def get_notifications(
    unread_only: bool = False,
    page: int = 1,
    per_page: int = 50,
    current_user=Depends(get_current_user),
    db=Depends(get_db),               # ← real dependency
):
    result = await NotificationService.get_my_notifications(
        db, current_user.id, unread_only, page, per_page
    )
    return result


@router.get("/count", response_model=dict)
async def get_unread_count(
    current_user=Depends(get_current_user),
    db=Depends(get_db),
    redis=Depends(get_redis),
):
    count = await NotificationService.get_unread_count(db, redis, current_user.id)
    return {"unread": count}


@router.patch("/{notification_id}/read", response_model=dict)
async def mark_notification_read(
    notification_id: UUID,
    current_user=Depends(get_current_user),
    db=Depends(get_db),
    redis=Depends(get_redis),
):
    await NotificationService.mark_read(db, notification_id, current_user.id)
    return {"status": "ok"}


@router.patch("/read-all", response_model=dict)
async def mark_all_read(
    current_user=Depends(get_current_user),
    db=Depends(get_db),
    redis=Depends(get_redis),
):
    await NotificationService.mark_all_read(db, current_user.id)
    return {"status": "ok"}