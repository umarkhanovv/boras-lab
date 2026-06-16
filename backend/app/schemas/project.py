from __future__ import annotations

from datetime import date
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, validator


class ProjectCreate(BaseModel):
    model_config = ConfigDict(str_max_length=300, extra="forbid")
    title: str = Field(..., min_length=5, max_length=300)
    description: str = Field(..., min_length=20)
    tech_stack: List[str] = Field(..., max_items=15)
    required_skills: List[UUID]
    team_size: int = Field(..., ge=1, le=20)
    duration_weeks: Optional[int] = Field(None, ge=1, le=52)
    budget_range: Optional[str] = Field(None, max_length=50)
    deadline: Optional[date] = None

    @validator("tech_stack", each_item=True)
    def non_empty_tech(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("tech_stack items must be non-empty strings")
        return v.strip()


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(str_max_length=300, extra="forbid")
    title: Optional[str] = Field(None, min_length=5, max_length=300)
    description: Optional[str] = Field(None, min_length=20)
    tech_stack: Optional[List[str]] = Field(None, max_items=15)
    required_skills: Optional[List[UUID]] = None
    team_size: Optional[int] = Field(None, ge=1, le=20)
    duration_weeks: Optional[int] = Field(None, ge=1, le=52)
    budget_range: Optional[str] = Field(None, max_length=50)
    deadline: Optional[date] = None

    @validator("tech_stack", each_item=True)
    def non_empty_tech(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("tech_stack items must be non-empty strings")
        return v.strip()


class SkillItem(BaseModel):
    id: UUID
    name: str

    class Config:
        orm_mode = True


class OwnerProfileResponse(BaseModel):
    id: UUID
    full_name: Optional[str]
    class Config:
        orm_mode = True


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    owner_id: UUID
    owner: OwnerProfileResponse
    title: str
    description: str
    status: str
    tech_stack: List[str]
    required_skills: List[SkillItem]
    team_size: int
    duration_weeks: Optional[int]
    budget_range: Optional[str]
    deadline: Optional[date]
    applications_count: int
    created_at: date
    updated_at: date


class ProjectStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: str

    @validator("status")
    def validate_status(cls, v: str) -> str:
        allowed = {"DRAFT", "OPEN", "IN_PROGRESS", "COMPLETED", "CANCELLED"}
        if v not in allowed:
            raise ValueError(f"Invalid status {v}, must be one of {allowed}")
        return v
