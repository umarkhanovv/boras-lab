"""SQLAlchemy models for projects, applications and project members.
"""

from __future__ import annotations

import uuid
from datetime import datetime, date
from typing import List, Optional

from sqlalchemy import (
    PrimaryKeyConstraint,
    DateTime,
    String,
    Text,
    Integer,
    SmallInteger,
    Date,
    JSON,
    CheckConstraint,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint(
            "status IN ('DRAFT','OPEN','IN_PROGRESS','COMPLETED','CANCELLED')",
            name="ck_projects_status",
        ),
        # Indexes are created via alembic, but we keep constraints here.
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="DRAFT")
    tech_stack: Mapped[list] = mapped_column(JSON, nullable=False, server_default="[]")
    required_skills: Mapped[list] = mapped_column(JSON, nullable=False, server_default="[]")
    team_size: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="1")
    duration_weeks: Mapped[Optional[int]] = mapped_column(SmallInteger)
    budget_range: Mapped[Optional[str]] = mapped_column(String(50))
    deadline: Mapped[Optional[date]] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    owner_profile: Mapped["OwnerProfile"] = relationship("OwnerProfile", back_populates="projects")
    applications: Mapped[List["Application"]] = relationship("Application", back_populates="project")
    members: Mapped[List["ProjectMember"]] = relationship("ProjectMember", back_populates="project")
    conversations: Mapped[List["Conversation"]] = relationship("Conversation", back_populates="project")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Project id={self.id} title={self.title}>"


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("student_id", "project_id", name="uq_application_student_project"),
        CheckConstraint(
            "status IN ('PENDING','REVIEWED','ACCEPTED','REJECTED')",
            name="ck_application_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    cover_letter: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="PENDING")
    applied_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    student_profile: Mapped["StudentProfile"] = relationship("StudentProfile", back_populates="applications")
    project: Mapped["Project"] = relationship("Project", back_populates="applications")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Application id={self.id} project_id={self.project_id} status={self.status}>"


class ProjectMember(Base):
    __tablename__ = "project_members"
    __table_args__ = (PrimaryKeyConstraint("project_id", "student_id", name="pk_project_members"),)

    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    role: Mapped[str] = mapped_column(String(100), nullable=False, server_default="Member")
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="members")
    student_profile: Mapped["StudentProfile"] = relationship("StudentProfile", back_populates="project_memberships")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ProjectMember project_id={self.project_id} student_id={self.student_id}>"
