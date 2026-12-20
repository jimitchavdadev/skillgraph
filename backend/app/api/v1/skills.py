"""Skill taxonomy CRUD endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_graph_repo, require_roles
from app.core.database import get_db
from app.models.user import User
from app.repositories.graph_repo import GraphStoreProtocol
from app.repositories.skill_repo import SkillRepository
from app.schemas.skill import SkillCreate, SkillResponse, SkillUpdate
from app.services.skill_service import SkillService

router = APIRouter(prefix="/skills", tags=["skills"])


@router.get("", response_model=list[SkillResponse])
async def list_skills(
    category: str | None = Query(default=None),
    domain: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> list[SkillResponse]:
    skills = await SkillRepository(db).list_all(
        category=category, domain=domain, search=search
    )
    return [SkillResponse.model_validate(s) for s in skills]


@router.post("", response_model=SkillResponse, status_code=201)
async def create_skill(
    payload: SkillCreate,
    _: User = Depends(require_roles("admin", "assessor")),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> SkillResponse:
    created = await SkillService(SkillRepository(db), graph).create_skill(payload)
    return SkillResponse.model_validate(created)


@router.patch("/{skill_id}", response_model=SkillResponse)
async def update_skill(
    skill_id: str,
    payload: SkillUpdate,
    _: User = Depends(require_roles("admin", "assessor")),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> SkillResponse:
    updated = await SkillService(SkillRepository(db), graph).update_skill(
        skill_id, payload
    )
    return SkillResponse.model_validate(updated)


@router.delete("/{skill_id}", status_code=204)
async def delete_skill(
    skill_id: str,
    _: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> None:
    await SkillService(SkillRepository(db), graph).delete_skill(skill_id)
