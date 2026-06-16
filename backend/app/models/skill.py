"""SQLAlchemy models for ``skills`` and ``student_skills`` association.

The ``Skill`` model stores a unique skill name, category and slug.  ``StudentSkill``
links a ``StudentProfile`` to a ``Skill`` with a proficiency level.
"""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import String, CheckConstraint, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (
        UniqueConstraint("name", name="uq_skill_name"),
        UniqueConstraint("slug", name="uq_skill_slug"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    # Relationship back to association table
    student_links: Mapped[list["StudentSkill"]] = relationship("StudentSkill", back_populates="skill")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Skill id={self.id} name={self.name}>"


class StudentSkill(Base):
    __tablename__ = "student_skills"
    __table_args__ = (
        CheckConstraint("proficiency IN ('BEGINNER','INTERMEDIATE','ADVANCED')", name="ck_student_skill_proficiency"),
        # Composite primary key handled by primary_key=True on both columns
    )

    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    skill_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    proficiency: Mapped[str] = mapped_column(String(15), nullable=False, server_default="BEGINNER")

    # Relationships
    student_profile: Mapped["StudentProfile"] = relationship("StudentProfile", back_populates="skills")
    skill: Mapped["Skill"] = relationship("Skill", back_populates="student_links")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<StudentSkill student_id={self.student_id} skill_id={self.skill_id} proficiency={self.proficiency}>"
