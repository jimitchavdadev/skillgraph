"""Gap analysis, role-fit ranking, and learning-path endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, get_graph_repo
from app.core.database import get_db
from app.models.learning_plan import LearningPlan
from app.models.user import User
from app.repositories.evidence_repo import EvidenceRepository
from app.repositories.graph_repo import GraphStoreProtocol
from app.repositories.role_repo import RoleRepository
from app.repositories.skill_repo import SkillRepository
from app.repositories.user_repo import UserRepository
from app.schemas.analytics import (
    GapAnalysisResponse,
    LearningPathResponse,
    RoleFitSummary,
    SavedLearningPlanResponse,
)
from app.services.evidence_service import EvidenceService
from app.services.gap_engine import analyze_role_gap, rank_roles_for_learner
from app.services.path_planner import generate_learning_path

router = APIRouter(prefix="/analytics", tags=["analytics"])


async def _resolve_target_learner(
    current_user: User, learner_id: str | None, db: AsyncSession
) -> User:
    if learner_id and current_user.role in ("assessor", "admin"):
        target = await UserRepository(db).get_by_id(learner_id)
        if not target:
            raise HTTPException(status_code=404, detail="Learner not found.")
        return target
    return current_user


@router.get("/gap-analysis/{role_id}", response_model=GapAnalysisResponse)
async def get_gap_analysis(
    role_id: str,
    learner_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> GapAnalysisResponse:
    learner = await _resolve_target_learner(user, learner_id, db)
    role = await RoleRepository(db).get_by_id(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role profile not found.")

    skills = await SkillRepository(db).list_all()
    edges = await graph.list_edges()
    prof = await EvidenceService(
        EvidenceRepository(db), SkillRepository(db), UserRepository(db)
    ).get_learner_proficiency_map(learner.id)
    return analyze_role_gap(learner, role, skills, edges, prof)


@router.get("/role-fit", response_model=list[RoleFitSummary])
async def get_role_fit_ranking(
    learner_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> list[RoleFitSummary]:
    learner = await _resolve_target_learner(user, learner_id, db)
    roles = await RoleRepository(db).list_all()
    skills = await SkillRepository(db).list_all()
    edges = await graph.list_edges()
    prof = await EvidenceService(
        EvidenceRepository(db), SkillRepository(db), UserRepository(db)
    ).get_learner_proficiency_map(learner.id)
    return rank_roles_for_learner(learner, roles, skills, edges, prof)


@router.get("/learning-path/{role_id}", response_model=LearningPathResponse)
async def get_learning_path(
    role_id: str,
    learner_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> LearningPathResponse:
    learner = await _resolve_target_learner(user, learner_id, db)
    role = await RoleRepository(db).get_by_id(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role profile not found.")

    skills = await SkillRepository(db).list_all()
    edges = await graph.list_edges()
    prof = await EvidenceService(
        EvidenceRepository(db), SkillRepository(db), UserRepository(db)
    ).get_learner_proficiency_map(learner.id)
    return generate_learning_path(learner.id, role, skills, edges, prof)


@router.post("/learning-plans/{role_id}", response_model=SavedLearningPlanResponse, status_code=201)
async def save_learning_plan(
    role_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    graph: GraphStoreProtocol = Depends(get_graph_repo),
) -> SavedLearningPlanResponse:
    role = await RoleRepository(db).get_by_id(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role profile not found.")
    skills = await SkillRepository(db).list_all()
    edges = await graph.list_edges()
    prof = await EvidenceService(
        EvidenceRepository(db), SkillRepository(db), UserRepository(db)
    ).get_learner_proficiency_map(user.id)
    path = generate_learning_path(user.id, role, skills, edges, prof)
    plan = LearningPlan(
        learner_id=user.id,
        role_profile_id=role.id,
        title=f"{role.title} Roadmap",
        steps=[step.model_dump() for step in path.steps],
        completed_skill_ids=[],
    )
    saved = await RoleRepository(db).save_plan(plan)
    return SavedLearningPlanResponse.model_validate(saved)


@router.get("/learning-plans", response_model=list[SavedLearningPlanResponse])
async def list_learning_plans(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[SavedLearningPlanResponse]:
    plans = await RoleRepository(db).list_plans(user.id)
    return [SavedLearningPlanResponse.model_validate(p) for p in plans]


@router.post("/learning-plans/{plan_id}/toggle/{skill_id}", response_model=SavedLearningPlanResponse)
async def toggle_plan_step(
    plan_id: str,
    skill_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SavedLearningPlanResponse:
    plan = await RoleRepository(db).get_plan(plan_id)
    if not plan or plan.learner_id != user.id:
        raise HTTPException(status_code=404, detail="Learning plan not found.")
    completed = list(plan.completed_skill_ids)
    if skill_id in completed:
        completed.remove(skill_id)
    else:
        completed.append(skill_id)
    plan.completed_skill_ids = completed
    await db.flush()
    await db.refresh(plan)
    return SavedLearningPlanResponse.model_validate(plan)
