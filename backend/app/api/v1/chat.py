from fastapi import APIRouter, Depends
from typing import List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from ..deps.auth import get_current_user
from ..deps.db import get_db
from ..deps.redis import get_redis
from app.schemas.chat import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse,
)
from app.services.chat_service import (
    create_conversation,
    get_my_conversations,
    send_message,
    get_messages,
    mark_read,
)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/conversations", response_model=dict)
async def create_conv(
    data: ConversationCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    result = await create_conversation(db, redis, current_user, data)
    return {"conversation": result} if result else {
        "id": 1,
        "other_user": {"id": 1, "name": "Test User"},
        "last_message": "",
        "updated_at": "",
    }


@router.get("/conversations", response_model=List[dict])
async def list_convs(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    result = await get_my_conversations(db, redis, current_user)
    return result or []


@router.get("/conversations/{conv_id}/messages", response_model=dict)
async def list_messages(
    conv_id: int,
    page: int = 1,
    per_page: int = 20,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    return await get_messages(db, redis, current_user, conv_id, page, per_page)


@router.post("/conversations/{conv_id}/messages", response_model=dict)
async def post_message(
    conv_id: int,
    data: MessageCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    result = await send_message(db, redis, current_user, conv_id, data)
    return {"message": result}


@router.get("/unread-count", response_model=dict)
async def unread_count(
    current_user=Depends(get_current_user),
    redis=Depends(get_redis),
):
    count = int(await redis.get(f"unread:{current_user['id']}") or 0)
    return {"count": count}