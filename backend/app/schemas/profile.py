# backend/app/schemas/profile.py
"""Pydantic schemas for Student and Owner profiles.

All fields follow the specification. Optional fields in the *Update* schemas use
``None`` defaults so FastAPI can distinguish between omitted and explicitly null
values.
"""

from __future__ import annotations

import uuid
from typing import List, Optional, Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Skill representation (used inside StudentProfileResponse)
# ---------------------------------------------------------------------------
class SkillItem(BaseModel):
    skill_id: uuid.UUID = Field(..., description="Skill UUID")
    name: str = Field(..., description="Human‑readable name")
    category: str = Field(..., description="Skill category")
    proficiency: Literal["BEGINNER", "INTERMEDIATE", "ADVANCED"] = Field(
        ..., description="Proficiency level"
    )

    class Config:
        orm_mode = True


class AddSkillRequest(BaseModel):
    skill_id: uuid.UUID = Field(..., description="Skill UUID to add")
    proficiency: Literal["BEGINNER", "INTERMEDIATE", "ADVANCED"] = Field(
        ..., description="Desired proficiency level"
    )


# ---------------------------------------------------------------------------
# Student profile schemas
# ---------------------------------------------------------------------------
class StudentProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    university: Optional[str] = None
    graduation_year: Optional[int] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    experience_level: Optional[Literal["JUNIOR", "MIDDLE", "SENIOR"]] = None

    class Config:
        orm_mode = True


class StudentProfileResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    full_name: Optional[str]
    bio: Optional[str]
    university: Optional[str]
    graduation_year: Optional[int]
    github_url: Optional[str]
    portfolio_url: Optional[str]
    cv_file_path: Optional[str]
    experience_level: Optional[str]
    trust_score: float
    total_projects_completed: int
    profile_views: int
    created_at: str
    updated_at: str
    profile_completeness: int
    skills: List[SkillItem] = []

    class Config:
        orm_mode = True


# ---------------------------------------------------------------------------
# Owner profile schemas
# ---------------------------------------------------------------------------
class OwnerProfileUpdate(BaseModel):
    company_name: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None

    class Config:
        orm_mode = True


class OwnerProfileResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    company_name: Optional[str]
    description: Optional[str]
    website: Optional[str]
    is_verified: bool
    created_at: str
    updated_at: str

    class Config:
        orm_mode = True
