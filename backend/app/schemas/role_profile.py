"""Pydantic schemas for employer role profiles and skill requirements."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class RoleRequirementInput(BaseModel):
    skill_id: str = Field(min_length=1, max_length=36)
    required_level: int = Field(default=3, ge=1, le=5)
    weight: float = Field(default=1.0, ge=0.1, le=5.0)
    is_mandatory: bool = True


class RoleProfileCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=3, max_length=120)
    department: str = Field(min_length=2, max_length=80)
    seniority: str = Field(min_length=2, max_length=40)
    description: str = Field(min_length=10, max_length=2000)
    requirements: list[RoleRequirementInput] = Field(min_length=1)


class RoleRequirementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    skill_id: str
    skill_name: str | None = None
    skill_slug: str | None = None
    required_level: int
    weight: float
    is_mandatory: bool


class RoleProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    title: str
    department: str
    seniority: str
    description: str
    created_at: datetime
    requirements: list[RoleRequirementResponse]
