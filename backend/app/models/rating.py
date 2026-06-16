"""SQLAlchemy model for user ratings on projects.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import SmallInteger, CheckConstraint, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class Rating(Base):
    __tablename__ = "ratings"
    __table_args__ = (
        UniqueConstraint("rater_id", "rated_user_id", "project_id", name="uq_rating_unique"),
        CheckConstraint("score BETWEEN 1 AND 5", name="ck_rating_score"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    rater_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    rated_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    rater: Mapped["User"] = relationship("User", foreign_keys=[rater_id], back_populates="ratings_given")
    rated_user: Mapped["User"] = relationship("User", foreign_keys=[rated_user_id], back_populates="ratings_received")
    project: Mapped["Project"] = relationship("Project")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Rating id={self.id} score={self.score}>"
