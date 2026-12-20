"""Pydantic schemas for skill taxonomy and prerequisite graph edges."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class SkillCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=64)
    domain: str = Field(min_length=2, max_length=64)
    difficulty_level: int = Field(default=2, ge=1, le=5)
    estimated_hours: int = Field(default=16, ge=1, le=500)
    description: str = Field(min_length=10, max_length=2000)
    tags: list[str] = Field(default_factory=list)
    rubric_criteria: list[str] = Field(default_factory=list)


class SkillUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    category: str | None = Field(default=None, min_length=2, max_length=64)
    domain: str | None = Field(default=None, min_length=2, max_length=64)
    difficulty_level: int | None = Field(default=None, ge=1, le=5)
    estimated_hours: int | None = Field(default=None, ge=1, le=500)
    description: str | None = Field(default=None, min_length=10, max_length=2000)
    tags: list[str] | None = None
    rubric_criteria: list[str] | None = None


class SkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    name: str
    category: str
    domain: str
    difficulty_level: int
    estimated_hours: int
    description: str
    tags: list[str]
    rubric_criteria: list[str]
    created_at: datetime


class PrerequisiteEdgeCreate(BaseModel):
    source_skill_id: str = Field(min_length=1, max_length=36)
    target_skill_id: str = Field(min_length=1, max_length=36)
    required_level: int = Field(default=3, ge=1, le=5)
    rationale: str = Field(default="Foundational dependency", max_length=300)


class PrerequisiteEdgeResponse(BaseModel):
    source_skill_id: str
    target_skill_id: str
    required_level: int
    rationale: str


class GraphNode(BaseModel):
    id: str
    slug: str
    name: str
    category: str
    domain: str
    difficulty_level: int
    estimated_hours: int
    depth: int = 0
    learner_level: int = 0
    verified: bool = False


class GraphSnapshotResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[PrerequisiteEdgeResponse]
