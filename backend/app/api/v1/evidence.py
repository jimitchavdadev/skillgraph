"""Learner evidence submission and assessor review endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User
from app.repositories.evidence_repo import EvidenceRepository
from app.repositories.skill_repo import SkillRepository
from app.repositories.user_repo import UserRepository
from app.schemas.evidence import (
    EvidenceCreate,
    EvidenceResponse,
    EvidenceReviewRequest,
)
from app.services.evidence_service import EvidenceService

router = APIRouter(prefix="/evidence", tags=["evidence"])


@router.get("", response_model=list[EvidenceResponse])
async def list_evidence(
    status_filter: str | None = Query(default=None, alias="status"),
    learner_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[EvidenceResponse]:
    effective_learner = user.id if user.role == "learner" else learner_id
    svc = EvidenceService(
        EvidenceRepository(db), SkillRepository(db), UserRepository(db)
    )
    return await svc.list_enriched(
        learner_id=effective_learner, status_filter=status_filter
    )


@router.post("", response_model=EvidenceResponse, status_code=201)
async def submit_evidence(
    payload: EvidenceCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> EvidenceResponse:
    svc = EvidenceService(
        EvidenceRepository(db), SkillRepository(db), UserRepository(db)
    )
    return await svc.submit(user.id, payload)


@router.post("/{evidence_id}/review", response_model=EvidenceResponse)
async def review_evidence(
    evidence_id: str,
    payload: EvidenceReviewRequest,
    assessor: User = Depends(require_roles("assessor", "admin")),
    db: AsyncSession = Depends(get_db),
) -> EvidenceResponse:
    svc = EvidenceService(
        EvidenceRepository(db), SkillRepository(db), UserRepository(db)
    )
    return await svc.review(evidence_id, assessor.id, payload)
