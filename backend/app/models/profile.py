"""SQLAlchemy models for ``student_profiles`` and ``owner_profiles``.

Both models reference ``User`` via a one‑to‑one relationship (unique foreign key).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import String, Text, Integer, SmallInteger, Numeric, CheckConstraint, UniqueConstraint, DateTime, Boolean, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_student_user"),
        CheckConstraint("experience_level IN ('JUNIOR','MIDDLE','SENIOR')", name="ck_student_experience"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(150))
    bio: Mapped[Optional[str]] = mapped_column(Text)
    university: Mapped[Optional[str]] = mapped_column(String(200))
    graduation_year: Mapped[Optional[int]] = mapped_column(SmallInteger)
    github_url: Mapped[Optional[str]] = mapped_column(String(300))
    portfolio_url: Mapped[Optional[str]] = mapped_column(String(300))
    cv_file_path: Mapped[Optional[str]] = mapped_column(String(500))
    experience_level: Mapped[str] = mapped_column(String(10), nullable=False, server_default="JUNIOR")
    trust_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, server_default="0.00")
    total_projects_completed: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    profile_views: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="student_profile")
    skills: Mapped[List["StudentSkill"]] = relationship("StudentSkill", back_populates="student_profile")
    applications: Mapped[List["Application"]] = relationship("Application", back_populates="student_profile")
    project_memberships: Mapped[List["ProjectMember"]] = relationship("ProjectMember", back_populates="student_profile")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<StudentProfile id={self.id} user_id={self.user_id}>"


class OwnerProfile(Base):
    __tablename__ = "owner_profiles"
    __table_args__ = (UniqueConstraint("user_id", name="uq_owner_user"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, nullable=False)
    company_name: Mapped[Optional[str]] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text)
    website: Mapped[Optional[str]] = mapped_column(String(300))
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="owner_profile")
    projects: Mapped[List["Project"]] = relationship("Project", back_populates="owner_profile")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<OwnerProfile id={self.id} user_id={self.user_id}>"
