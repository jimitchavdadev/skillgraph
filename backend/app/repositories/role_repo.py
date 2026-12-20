"""RoleProfile and LearningPlan data access repository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.learning_plan import LearningPlan
from app.models.role_profile import RoleProfile


class RoleRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, role_id: str) -> RoleProfile | None:
        return await self._db.get(RoleProfile, role_id)

    async def get_by_slug(self, slug: str) -> RoleProfile | None:
        result = await self._db.execute(
            select(RoleProfile).where(RoleProfile.slug == slug)
        )
        return result.scalar_one_or_none()

    async def list_all(self) -> list[RoleProfile]:
        result = await self._db.execute(
            select(RoleProfile).order_by(RoleProfile.title)
        )
        return list(result.scalars().all())

    async def create(self, role: RoleProfile) -> RoleProfile:
        self._db.add(role)
        await self._db.flush()
        await self._db.refresh(role)
        return role

    async def list_plans(self, learner_id: str) -> list[LearningPlan]:
        result = await self._db.execute(
            select(LearningPlan)
            .where(LearningPlan.learner_id == learner_id)
            .order_by(LearningPlan.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_plan(self, plan_id: str) -> LearningPlan | None:
        return await self._db.get(LearningPlan, plan_id)

    async def save_plan(self, plan: LearningPlan) -> LearningPlan:
        self._db.add(plan)
        await self._db.flush()
        await self._db.refresh(plan)
        return plan
