"""Skill taxonomy and prerequisite graph orchestration service."""

from collections import defaultdict, deque
from fastapi import HTTPException, status
from app.models.skill import Skill
from app.repositories.graph_repo import GraphStoreProtocol
from app.repositories.skill_repo import SkillRepository
from app.schemas.skill import (
    GraphNode,
    GraphSnapshotResponse,
    PrerequisiteEdgeCreate,
    PrerequisiteEdgeResponse,
    SkillCreate,
    SkillUpdate,
)


def compute_topological_depths(
    skill_ids: list[str], edges: list[PrerequisiteEdgeResponse]
) -> dict[str, int]:
    """Compute longest-path topological depth for DAG layout."""
    in_degree: dict[str, int] = {sid: 0 for sid in skill_ids}
    children: dict[str, list[str]] = defaultdict(list)
    for edge in edges:
        if edge.source_skill_id in in_degree and edge.target_skill_id in in_degree:
            children[edge.source_skill_id].append(edge.target_skill_id)
            in_degree[edge.target_skill_id] += 1

    depths: dict[str, int] = {sid: 0 for sid in skill_ids}
    queue = deque([sid for sid, deg in in_degree.items() if deg == 0])
    while queue:
        current = queue.popleft()
        for nxt in children[current]:
            depths[nxt] = max(depths[nxt], depths[current] + 1)
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)
    return depths


class SkillService:
    def __init__(
        self, skill_repo: SkillRepository, graph_repo: GraphStoreProtocol
    ) -> None:
        self._skills = skill_repo
        self._graph = graph_repo

    async def create_skill(self, payload: SkillCreate) -> Skill:
        if await self._skills.get_by_slug(payload.slug):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Skill slug '{payload.slug}' already exists.",
            )
        skill = Skill(**payload.model_dump())
        created = await self._skills.create(skill)
        await self._graph.upsert_skill(created)
        return created

    async def update_skill(self, skill_id: str, payload: SkillUpdate) -> Skill:
        skill = await self._skills.get_by_id(skill_id)
        if not skill:
            raise HTTPException(status_code=404, detail="Skill not found.")
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(skill, field, value)
        await self._graph.upsert_skill(skill)
        return skill

    async def delete_skill(self, skill_id: str) -> None:
        skill = await self._skills.get_by_id(skill_id)
        if not skill:
            raise HTTPException(status_code=404, detail="Skill not found.")
        await self._skills.delete(skill)
        await self._graph.delete_skill(skill_id)

    async def add_prerequisite(
        self, payload: PrerequisiteEdgeCreate
    ) -> PrerequisiteEdgeResponse:
        src = await self._skills.get_by_id(payload.source_skill_id)
        tgt = await self._skills.get_by_id(payload.target_skill_id)
        if not src or not tgt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Both source and target skills must exist.",
            )
        await self._graph.upsert_skill(src)
        await self._graph.upsert_skill(tgt)
        try:
            return await self._graph.add_edge(
                payload.source_skill_id,
                payload.target_skill_id,
                payload.required_level,
                payload.rationale,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(exc),
            ) from exc

    async def remove_prerequisite(self, source_id: str, target_id: str) -> None:
        removed = await self._graph.remove_edge(source_id, target_id)
        if not removed:
            raise HTTPException(status_code=404, detail="Prerequisite edge not found.")

    async def get_graph_snapshot(
        self, proficiency_map: dict[str, dict] | None = None
    ) -> GraphSnapshotResponse:
        skills = await self._skills.list_all()
        edges = await self._graph.list_edges()
        depths = compute_topological_depths([s.id for s in skills], edges)
        prof = proficiency_map or {}

        nodes = [
            GraphNode(
                id=s.id,
                slug=s.slug,
                name=s.name,
                category=s.category,
                domain=s.domain,
                difficulty_level=s.difficulty_level,
                estimated_hours=s.estimated_hours,
                depth=depths.get(s.id, 0),
                learner_level=prof.get(s.id, {}).get("current_level", 0),
                verified=bool(prof.get(s.id, {}).get("verified", False)),
            )
            for s in skills
        ]
        return GraphSnapshotResponse(nodes=nodes, edges=edges)
