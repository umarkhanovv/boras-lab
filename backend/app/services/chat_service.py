from typing import List, Optional
from app.schemas.chat import ConversationCreate, ConversationResponse, MessageCreate, MessageResponse

async def create_conversation(user_id: str, conv_data: ConversationCreate) -> ConversationResponse:
    return ConversationResponse(id="temp", user_id=user_id, title=conv_data.title, created_at=None, updated_at=None)

async def get_my_conversations(user_id: str, skip: int = 0, limit: int = 100) -> List[ConversationResponse]:
    return []

async def send_message(conversation_id: str, user_id: str, msg_data: MessageCreate) -> MessageResponse:
    return MessageResponse(id="temp", conversation_id=conversation_id, role=msg_data.role, content=msg_data.content, created_at=None)

async def get_messages(conversation_id: str, user_id: str, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
    return []

async def mark_read(conversation_id: str, user_id: str, message_ids: List[str]) -> bool:
    return True
