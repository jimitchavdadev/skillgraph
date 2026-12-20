"""DAG-aware topological learning-path generator."""

from collections import defaultdict, deque
from app.models.role_profile import RoleProfile
from app.models.skill import Skill
from app.schemas.analytics import LearningPathResponse, LearningPathStep
from app.schemas.skill import PrerequisiteEdgeResponse


def generate_learning_path(
    learner_id: str,
    role: RoleProfile,
    skills: list[Skill],
    edges: list[PrerequisiteEdgeResponse],
    proficiency: dict[str, dict],
) -> LearningPathResponse:
    """Build a topologically ordered learning path closing role skill gaps."""
    skills_by_id = {s.id: s for s in skills}
    prereqs_of: dict[str, list[PrerequisiteEdgeResponse]] = defaultdict(list)
    children_of: dict[str, list[str]] = defaultdict(list)
    for edge in edges:
        prereqs_of[edge.target_skill_id].append(edge)
        children_of[edge.source_skill_id].append(edge.target_skill_id)

    target_levels: dict[str, int] = {
        req.skill_id: req.required_level for req in role.requirements
    }
    needed_ids: set[str] = set()
    queue: deque[str] = deque()

    for req in role.requirements:
        current = int(proficiency.get(req.skill_id, {}).get("current_level", 0))
        if current < req.required_level and req.skill_id in skills_by_id:
            needed_ids.add(req.skill_id)
            queue.append(req.skill_id)

    while queue:
        sid = queue.popleft()
        for edge in prereqs_of.get(sid, []):
            src_id = edge.source_skill_id
            if src_id not in skills_by_id:
                continue
            current_src = int(proficiency.get(src_id, {}).get("current_level", 0))
            prev_target = target_levels.get(src_id, 0)
            target_levels[src_id] = max(prev_target, edge.required_level)
            if current_src < target_levels[src_id] and src_id not in needed_ids:
                needed_ids.add(src_id)
                queue.append(src_id)

    in_degree: dict[str, int] = {sid: 0 for sid in needed_ids}
    for sid in needed_ids:
        for edge in prereqs_of.get(sid, []):
            if edge.source_skill_id in needed_ids:
                in_degree[sid] += 1

    phase_of: dict[str, int] = {sid: 1 for sid in needed_ids}
    ready = deque(
        sorted(
            [sid for sid, deg in in_degree.items() if deg == 0],
            key=lambda i: skills_by_id[i].difficulty_level,
        )
    )
    ordered_ids: list[str] = []
    while ready:
        cur = ready.popleft()
        ordered_ids.append(cur)
        for nxt in children_of.get(cur, []):
            if nxt in in_degree:
                phase_of[nxt] = max(phase_of[nxt], phase_of[cur] + 1)
                in_degree[nxt] -= 1
                if in_degree[nxt] == 0:
                    ready.append(nxt)

    for sid in sorted(needed_ids):
        if sid not in ordered_ids:
            ordered_ids.append(sid)

    steps: list[LearningPathStep] = []
    total_hours = 0
    for idx, sid in enumerate(ordered_ids, start=1):
        skill = skills_by_id[sid]
        current = int(proficiency.get(sid, {}).get("current_level", 0))
        target = target_levels.get(sid, skill.difficulty_level)
        gap_ratio = max(0.25, (target - current) / max(1, target))
        est_hours = max(4, round(skill.estimated_hours * gap_ratio))
        total_hours += est_hours

        prereq_names = [
            skills_by_id[e.source_skill_id].name
            for e in prereqs_of.get(sid, [])
            if e.source_skill_id in skills_by_id
        ]
        unlock_names = [
            skills_by_id[cid].name
            for cid in children_of.get(sid, [])
            if cid in needed_ids and cid in skills_by_id
        ]
        is_direct_role_req = any(r.skill_id == sid for r in role.requirements)
        rationale = (
            f"Direct target for {role.title} (level {current} -> {target})."
            if is_direct_role_req
            else f"Foundational prerequisite unlocking {', '.join(unlock_names) or 'target skills'}."
        )
        steps.append(
            LearningPathStep(
                order=idx,
                phase=phase_of[sid],
                skill_id=sid,
                skill_slug=skill.slug,
                skill_name=skill.name,
                category=skill.category,
                difficulty_level=skill.difficulty_level,
                estimated_hours=est_hours,
                current_level=current,
                target_level=target,
                prerequisites=prereq_names,
                unlocks=unlock_names,
                rationale=rationale,
            )
        )

    return LearningPathResponse(
        learner_id=learner_id,
        role_id=role.id,
        role_title=role.title,
        total_steps=len(steps),
        total_estimated_hours=total_hours,
        steps=steps,
    )
