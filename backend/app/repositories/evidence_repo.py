"""SkillEvidence data access repository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.evidence import SkillEvidence


class EvidenceRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, evidence_id: str) -> SkillEvidence | None:
        return await self._db.get(SkillEvidence, evidence_id)

    async def list_filtered(
        self,
        learner_id: str | None = None,
        status: str | None = None,
        skill_id: str | None = None,
    ) -> list[SkillEvidence]:
        stmt = select(SkillEvidence)
        if learner_id:
            stmt = stmt.where(SkillEvidence.learner_id == learner_id)
        if status:
            stmt = stmt.where(SkillEvidence.status == status)
        if skill_id:
            stmt = stmt.where(SkillEvidence.skill_id == skill_id)
        stmt = stmt.order_by(SkillEvidence.created_at.desc())
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, evidence: SkillEvidence) -> SkillEvidence:
        self._db.add(evidence)
        await self._db.flush()
        await self._db.refresh(evidence)
        return evidence

    async def save(self, evidence: SkillEvidence) -> SkillEvidence:
        await self._db.flush()
        await self._db.refresh(evidence)
        return evidence
