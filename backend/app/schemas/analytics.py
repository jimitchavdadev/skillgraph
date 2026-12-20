"""Pydantic schemas for gap analysis and topological learning-path planning."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SkillGapItem(BaseModel):
    skill_id: str
    skill_slug: str
    skill_name: str
    category: str
    required_level: int
    current_level: int
    verified_level: int | None
    self_level: int | None
    gap: int
    weight: float
    is_mandatory: bool
    priority_score: float
    blocked_by_prerequisites: list[str]
    status: str


class GapAnalysisResponse(BaseModel):
    learner_id: str
    learner_name: str
    role_id: str
    role_title: str
    readiness_score: float
    verified_readiness_score: float
    semantic_alignment_score: float
    mandatory_met: int
    mandatory_total: int
    summary: str
    items: list[SkillGapItem]


class RoleFitSummary(BaseModel):
    role_id: str
    role_slug: str
    role_title: str
    department: str
    seniority: str
    readiness_score: float
    verified_readiness_score: float
    semantic_alignment_score: float
    missing_mandatory_count: int


class LearningPathStep(BaseModel):
    order: int
    phase: int
    skill_id: str
    skill_slug: str
    skill_name: str
    category: str
    difficulty_level: int
    estimated_hours: int
    current_level: int
    target_level: int
    prerequisites: list[str]
    unlocks: list[str]
    rationale: str


class LearningPathResponse(BaseModel):
    learner_id: str
    role_id: str
    role_title: str
    total_steps: int
    total_estimated_hours: int
    steps: list[LearningPathStep]


class SavedLearningPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    learner_id: str
    role_profile_id: str
    title: str
    steps: list[dict]
    completed_skill_ids: list[str]
    created_at: datetime
