"""Prerequisite DAG endpoints backed by Neo4j."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_graph_repo, get_optional_user, require_roles
from app.core.database import get_db
from app.models.user import User
from app.repositories.evidence_repo import EvidenceRepository
from app.repositories.graph_repo import GraphStoreProtocol
from app.repositories.skill_repo import SkillRepository
from app.repositories.user_repo import UserRepository
from app.schemas.skill import (
    GraphSnapshotResponse,
    PrerequisiteEdgeCreate,
    PrerequisiteEdgeResponse,
)
from app.services.evidence_service import EvidenceService
from app.services.skill_service import SkillService

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("", response_model=GraphSnapshotResponse)
async def get_graph(
    learner_id: str | None = Query(default=None),
    current_user: User | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> GraphSnapshotResponse:
    target_learner = learner_id or (
        current_user.id if current_user and current_user.role == "learner" else None
    )
    proficiency: dict[str, dict] = {}
    if target_learner:
        ev_svc = EvidenceService(
            EvidenceRepository(db), SkillRepository(db), UserRepository(db)
        )
        proficiency = await ev_svc.get_learner_proficiency_map(target_learner)
    return await SkillService(SkillRepository(db), graph).get_graph_snapshot(
        proficiency
    )


@router.post("/prerequisites", response_model=PrerequisiteEdgeResponse, status_code=201)
async def add_prerequisite(
    payload: PrerequisiteEdgeCreate,
    _: User = Depends(require_roles("admin", "assessor")),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> PrerequisiteEdgeResponse:
    return await SkillService(SkillRepository(db), graph).add_prerequisite(payload)


@router.delete("/prerequisites", status_code=204)
async def remove_prerequisite(
    source_skill_id: str = Query(...),
    target_skill_id: str = Query(...),
    _: User = Depends(require_roles("admin", "assessor")),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> None:
    await SkillService(SkillRepository(db), graph).remove_prerequisite(
        source_skill_id, target_skill_id
    )
