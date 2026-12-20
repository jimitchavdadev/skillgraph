"""Employer role profile endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.role_profile import RoleProfile, RoleSkillRequirement
from app.models.user import User
from app.repositories.role_repo import RoleRepository
from app.repositories.skill_repo import SkillRepository
from app.schemas.role_profile import (
    RoleProfileCreate,
    RoleProfileResponse,
    RoleRequirementResponse,
)

router = APIRouter(prefix="/roles", tags=["roles"])


async def _serialize_role(role: RoleProfile, db: AsyncSession) -> RoleProfileResponse:
    skill_repo = SkillRepository(db)
    reqs: list[RoleRequirementResponse] = []
    for req in role.requirements:
        skill = await skill_repo.get_by_id(req.skill_id)
        reqs.append(
            RoleRequirementResponse(
                id=req.id,
                skill_id=req.skill_id,
                skill_name=skill.name if skill else None,
                skill_slug=skill.slug if skill else None,
                required_level=req.required_level,
                weight=req.weight,
                is_mandatory=req.is_mandatory,
            )
        )
    return RoleProfileResponse(
        id=role.id,
        slug=role.slug,
        title=role.title,
        department=role.department,
        seniority=role.seniority,
        description=role.description,
        created_at=role.created_at,
        requirements=reqs,
    )


@router.get("", response_model=list[RoleProfileResponse])
async def list_roles(db: AsyncSession = Depends(get_db)) -> list[RoleProfileResponse]:
    roles = await RoleRepository(db).list_all()
    return [await _serialize_role(r, db) for r in roles]


@router.post("", response_model=RoleProfileResponse, status_code=201)
async def create_role(
    payload: RoleProfileCreate,
    admin: User = Depends(require_roles("admin", "assessor")),
    db: AsyncSession = Depends(get_db),
) -> RoleProfileResponse:
    role_repo = RoleRepository(db)
    skill_repo = SkillRepository(db)
    if await role_repo.get_by_slug(payload.slug):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Role slug '{payload.slug}' already exists.",
        )
    role_obj = RoleProfile(
        slug=payload.slug,
        title=payload.title.strip(),
        department=payload.department.strip(),
        seniority=payload.seniority.strip(),
        description=payload.description.strip(),
        created_by=admin.id,
    )
    for req in payload.requirements:
        if not await skill_repo.get_by_id(req.skill_id):
            raise HTTPException(
                status_code=404, detail=f"Skill '{req.skill_id}' not found."
            )
        role_obj.requirements.append(
            RoleSkillRequirement(
                skill_id=req.skill_id,
                required_level=req.required_level,
                weight=req.weight,
                is_mandatory=req.is_mandatory,
            )
        )
    created = await role_repo.create(role_obj)
    return await _serialize_role(created, db)
