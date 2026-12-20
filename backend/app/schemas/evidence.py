"""Pydantic schemas for learner evidence submission and assessor review."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


EvidenceStatus = Literal["pending", "verified", "needs_revision"]


class EvidenceCreate(BaseModel):
    skill_id: str = Field(min_length=1, max_length=36)
    self_level: int = Field(ge=1, le=5)
    summary: str = Field(min_length=15, max_length=2500)
    artifact_url: str | None = Field(default=None, max_length=500)
    hours_practiced: int = Field(default=8, ge=0, le=5000)


class EvidenceReviewRequest(BaseModel):
    status: Literal["verified", "needs_revision"]
    verified_level: int | None = Field(default=None, ge=1, le=5)
    assessor_notes: str = Field(min_length=5, max_length=2000)


class EvidenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    learner_id: str
    learner_name: str | None = None
    skill_id: str
    skill_name: str | None = None
    skill_slug: str | None = None
    self_level: int
    verified_level: int | None
    status: EvidenceStatus
    summary: str
    artifact_url: str | None
    hours_practiced: int
    assessor_id: str | None
    assessor_notes: str | None
    reviewed_at: datetime | None
    created_at: datetime
