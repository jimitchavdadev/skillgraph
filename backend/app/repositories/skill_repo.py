"""Skill taxonomy data access repository."""

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.skill import Skill


class SkillRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, skill_id: str) -> Skill | None:
        return await self._db.get(Skill, skill_id)

    async def get_by_slug(self, slug: str) -> Skill | None:
        result = await self._db.execute(select(Skill).where(Skill.slug == slug))
        return result.scalar_one_or_none()

    async def list_all(
        self,
        category: str | None = None,
        domain: str | None = None,
        search: str | None = None,
    ) -> list[Skill]:
        stmt = select(Skill)
        if category:
            stmt = stmt.where(Skill.category == category)
        if domain:
            stmt = stmt.where(Skill.domain == domain)
        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(Skill.name.ilike(pattern), Skill.description.ilike(pattern))
            )
        stmt = stmt.order_by(Skill.difficulty_level, Skill.name)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, skill: Skill) -> Skill:
        self._db.add(skill)
        await self._db.flush()
        await self._db.refresh(skill)
        return skill

    async def delete(self, skill: Skill) -> None:
        await self._db.delete(skill)
        await self._db.flush()
