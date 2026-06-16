"""SQLAlchemy model for the ``users`` table.

All tables inherit from ``Base`` defined in ``backend/app/core/database.py``.
The model uses SQLAlchemy 2.0 style ``Mapped`` annotations.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import List

from sqlalchemy import String, Boolean, DateTime, func, CheckConstraint, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('STUDENT','OWNER','ADMIN')", name="ck_users_role"),
        UniqueConstraint("email", name="uq_users_email"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships – these are optional and lazy‑loaded by default.
    student_profile: Mapped["StudentProfile"] = relationship("StudentProfile", back_populates="user", uselist=False)
    owner_profile: Mapped["OwnerProfile"] = relationship("OwnerProfile", back_populates="user", uselist=False)
    conversations: Mapped[List["ConversationParticipant"]] = relationship("ConversationParticipant", back_populates="user")
    messages_sent: Mapped[List["Message"]] = relationship("Message", back_populates="sender")
    notifications: Mapped[List["Notification"]] = relationship("Notification", back_populates="user")
    ratings_given: Mapped[List["Rating"]] = relationship("Rating", back_populates="rater", foreign_keys="Rating.rater_id")
    ratings_received: Mapped[List["Rating"]] = relationship("Rating", back_populates="rated_user", foreign_keys="Rating.rated_user_id")
    verification_requests: Mapped[List["VerificationRequest"]] = relationship("VerificationRequest", back_populates="user")

    def __repr__(self) -> str:  # pragma: no cover – simple debug helper
        return f"<User id={self.id} email={self.email} role={self.role}>"
