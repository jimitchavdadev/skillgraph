"""Evidence submission, assessor verification, and proficiency aggregation."""

from datetime import datetime, timezone
from fastapi import HTTPException, status
from app.models.evidence import SkillEvidence
from app.repositories.evidence_repo import EvidenceRepository
from app.repositories.skill_repo import SkillRepository
from app.repositories.user_repo import UserRepository
from app.schemas.evidence import (
    EvidenceCreate,
    EvidenceResponse,
    EvidenceReviewRequest,
)


class EvidenceService:
    def __init__(
        self,
        evidence_repo: EvidenceRepository,
        skill_repo: SkillRepository,
        user_repo: UserRepository,
    ) -> None:
        self._evidence = evidence_repo
        self._skills = skill_repo
        self._users = user_repo

    async def submit(self, learner_id: str, payload: EvidenceCreate) -> EvidenceResponse:
        skill = await self._skills.get_by_id(payload.skill_id)
        if not skill:
            raise HTTPException(status_code=404, detail="Skill not found.")
        item = SkillEvidence(
            learner_id=learner_id,
            skill_id=payload.skill_id,
            self_level=payload.self_level,
            summary=payload.summary.strip(),
            artifact_url=payload.artifact_url.strip() if payload.artifact_url else None,
            hours_practiced=payload.hours_practiced,
            status="pending",
        )
        created = await self._evidence.create(item)
        return await self._enrich(created)

    async def review(
        self, evidence_id: str, assessor_id: str, payload: EvidenceReviewRequest
    ) -> EvidenceResponse:
        item = await self._evidence.get_by_id(evidence_id)
        if not item:
            raise HTTPException(status_code=404, detail="Evidence submission not found.")
        if item.learner_id == assessor_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Assessors cannot verify their own skill evidence.",
            )
        if payload.status == "verified" and payload.verified_level is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="verified_level is required when approving evidence.",
            )
        item.status = payload.status
        item.verified_level = (
            payload.verified_level if payload.status == "verified" else None
        )
        item.assessor_id = assessor_id
        item.assessor_notes = payload.assessor_notes.strip()
        item.reviewed_at = datetime.now(timezone.utc)
        saved = await self._evidence.save(item)
        return await self._enrich(saved)

    async def list_enriched(
        self,
        learner_id: str | None = None,
        status_filter: str | None = None,
    ) -> list[EvidenceResponse]:
        items = await self._evidence.list_filtered(
            learner_id=learner_id, status=status_filter
        )
        return [await self._enrich(item) for item in items]

    async def get_learner_proficiency_map(self, learner_id: str) -> dict[str, dict]:
        items = await self._evidence.list_filtered(learner_id=learner_id)
        prof: dict[str, dict] = {}
        for item in items:
            slot = prof.setdefault(
                item.skill_id,
                {"self_level": 0, "verified_level": None, "current_level": 0, "verified": False},
            )
            slot["self_level"] = max(slot["self_level"], item.self_level)
            if item.status == "verified" and item.verified_level is not None:
                prev_v = slot["verified_level"] or 0
                slot["verified_level"] = max(prev_v, item.verified_level)
                slot["verified"] = True
            slot["current_level"] = (
                slot["verified_level"]
                if slot["verified_level"] is not None
                else slot["self_level"]
            )
        return prof

    async def _enrich(self, item: SkillEvidence) -> EvidenceResponse:
        learner = await self._users.get_by_id(item.learner_id)
        skill = await self._skills.get_by_id(item.skill_id)
        return EvidenceResponse(
            id=item.id,
            learner_id=item.learner_id,
            learner_name=learner.full_name if learner else None,
            skill_id=item.skill_id,
            skill_name=skill.name if skill else None,
            skill_slug=skill.slug if skill else None,
            self_level=item.self_level,
            verified_level=item.verified_level,
            status=item.status,  # type: ignore[arg-type]
            summary=item.summary,
            artifact_url=item.artifact_url,
            hours_practiced=item.hours_practiced,
            assessor_id=item.assessor_id,
            assessor_notes=item.assessor_notes,
            reviewed_at=item.reviewed_at,
            created_at=item.created_at,
        )
