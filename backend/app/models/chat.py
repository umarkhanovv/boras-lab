"""SQLAlchemy models for conversations, participants and messages.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import String, Text, Boolean, DateTime, CheckConstraint, PrimaryKeyConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    project_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="conversations")
    participants: Mapped[List["ConversationParticipant"]] = relationship("ConversationParticipant", back_populates="conversation")
    messages: Mapped[List["Message"]] = relationship("Message", back_populates="conversation")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Conversation id={self.id}>"


class ConversationParticipant(Base):
    __tablename__ = "conversation_participants"
    __table_args__ = (PrimaryKeyConstraint("conversation_id", "user_id", name="pk_conversation_participant"),)

    conversation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)

    # Relationships
    conversation: Mapped["Conversation"] = relationship("Conversation", back_populates="participants")
    user: Mapped["User"] = relationship("User", back_populates="conversations")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ConversationParticipant conv={self.conversation_id} user={self.user_id}>"


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (CheckConstraint("is_read IN (true, false)", name="ck_message_is_read"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    conversation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    sender_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    conversation: Mapped["Conversation"] = relationship("Conversation", back_populates="messages")
    sender: Mapped["User"] = relationship("User", back_populates="messages_sent")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Message id={self.id} sender={self.sender_id}>"
