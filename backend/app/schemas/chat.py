from pydantic import BaseModel

class ConversationCreate(BaseModel):
    user_id: int

class ConversationResponse(BaseModel):
    id: int
    other_user: dict
    last_message: str | None = None
    updated_at: str | None = None

class MessageCreate(BaseModel):
    content: str

class MessageResponse(BaseModel):
    id: int
    content: str | None = None
    created_at: str | None = None