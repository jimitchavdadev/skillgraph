"""Pandas & scikit-learn competency gap analysis and role-fit scoring."""

from collections import defaultdict
import pandas as pd
from app.models.role_profile import RoleProfile
from app.models.skill import Skill
from app.models.user import User
from app.schemas.analytics import GapAnalysisResponse, RoleFitSummary, SkillGapItem
from app.schemas.skill import PrerequisiteEdgeResponse
from app.services.semantic_fit import compute_semantic_alignment


def analyze_role_gap(
    learner: User,
    role: RoleProfile,
    skills: list[Skill],
    edges: list[PrerequisiteEdgeResponse],
    proficiency: dict[str, dict],
) -> GapAnalysisResponse:
    """Score learner readiness and rank prioritized competency gaps via Pandas."""
    skills_by_id = {s.id: s for s in skills}
    prereqs_by_target: dict[str, list[PrerequisiteEdgeResponse]] = defaultdict(list)
    unlock_counts: dict[str, int] = defaultdict(int)
    for edge in edges:
        prereqs_by_target[edge.target_skill_id].append(edge)
        unlock_counts[edge.source_skill_id] += 1

    rows = []
    for req in role.requirements:
        skill = skills_by_id.get(req.skill_id)
        if not skill:
            continue
        p = proficiency.get(req.skill_id, {})
        current = int(p.get("current_level", 0))
        verified = p.get("verified_level")
        self_lvl = p.get("self_level") if p.get("self_level", 0) > 0 else None
        gap = max(0, req.required_level - current)

        blockers = []
        for edge in prereqs_by_target.get(req.skill_id, []):
            src_lvl = int(proficiency.get(edge.source_skill_id, {}).get("current_level", 0))
            if src_lvl < edge.required_level:
                src_skill = skills_by_id.get(edge.source_skill_id)
                if src_skill:
                    blockers.append(src_skill.name)

        unlock_factor = 1.0 + 0.25 * unlock_counts.get(req.skill_id, 0)
        mandatory_factor = 1.5 if req.is_mandatory else 1.0
        priority = round(gap * req.weight * unlock_factor * mandatory_factor, 2)
        status_label = (
            "mastered"
            if gap == 0 and verified is not None and verified >= req.required_level
            else "met_self"
            if gap == 0
            else "blocked"
            if blockers
            else "gap"
        )
        rows.append(
            {
                "skill_id": skill.id,
                "skill_slug": skill.slug,
                "skill_name": skill.name,
                "category": skill.category,
                "required_level": req.required_level,
                "current_level": current,
                "verified_level": verified,
                "self_level": self_lvl,
                "gap": gap,
                "weight": req.weight,
                "is_mandatory": req.is_mandatory,
                "priority_score": priority,
                "blocked_by_prerequisites": blockers,
                "status": status_label,
                "attained_ratio": min(current, req.required_level) / req.required_level,
                "verified_ratio": min(verified or 0, req.required_level)
                / req.required_level,
            }
        )

    if not rows:
        return GapAnalysisResponse(
            learner_id=learner.id,
            learner_name=learner.full_name,
            role_id=role.id,
            role_title=role.title,
            readiness_score=0.0,
            verified_readiness_score=0.0,
            semantic_alignment_score=0.0,
            mandatory_met=0,
            mandatory_total=0,
            summary="No requirements configured for this role profile.",
            items=[],
        )

    df = pd.DataFrame(rows)
    total_weight = float(df["weight"].sum())
    readiness = round(
        float((df["attained_ratio"] * df["weight"]).sum() / total_weight) * 100.0, 1
    )
    verified_readiness = round(
        float((df["verified_ratio"] * df["weight"]).sum() / total_weight) * 100.0, 1
    )
    mandatory_df = df[df["is_mandatory"]]
    mandatory_total = int(len(mandatory_df))
    mandatory_met = int((mandatory_df["gap"] == 0).sum())
    semantic_score = compute_semantic_alignment(skills_by_id, proficiency, role)

    sorted_df = df.sort_values(by=["priority_score", "gap"], ascending=[False, False])
    items = [
        SkillGapItem(
            skill_id=r["skill_id"],
            skill_slug=r["skill_slug"],
            skill_name=r["skill_name"],
            category=r["category"],
            required_level=int(r["required_level"]),
            current_level=int(r["current_level"]),
            verified_level=int(r["verified_level"]) if pd.notna(r["verified_level"]) else None,
            self_level=int(r["self_level"]) if pd.notna(r["self_level"]) else None,
            gap=int(r["gap"]),
            weight=float(r["weight"]),
            is_mandatory=bool(r["is_mandatory"]),
            priority_score=float(r["priority_score"]),
            blocked_by_prerequisites=list(r["blocked_by_prerequisites"]),
            status=str(r["status"]),
        )
        for r in sorted_df.to_dict(orient="records")
    ]

    summary = (
        f"{learner.full_name} is {readiness}% ready ({verified_readiness}% assessor-verified) "
        f"for {role.title}, meeting {mandatory_met}/{mandatory_total} mandatory skills."
    )
    return GapAnalysisResponse(
        learner_id=learner.id,
        learner_name=learner.full_name,
        role_id=role.id,
        role_title=role.title,
        readiness_score=readiness,
        verified_readiness_score=verified_readiness,
        semantic_alignment_score=semantic_score,
        mandatory_met=mandatory_met,
        mandatory_total=mandatory_total,
        summary=summary,
        items=items,
    )


def rank_roles_for_learner(
    learner: User,
    roles: list[RoleProfile],
    skills: list[Skill],
    edges: list[PrerequisiteEdgeResponse],
    proficiency: dict[str, dict],
) -> list[RoleFitSummary]:
    """Evaluate and sort all target roles by composite readiness."""
    summaries: list[RoleFitSummary] = []
    for role in roles:
        analysis = analyze_role_gap(learner, role, skills, edges, proficiency)
        missing_mandatory = analysis.mandatory_total - analysis.mandatory_met
        summaries.append(
            RoleFitSummary(
                role_id=role.id,
                role_slug=role.slug,
                role_title=role.title,
                department=role.department,
                seniority=role.seniority,
                readiness_score=analysis.readiness_score,
                verified_readiness_score=analysis.verified_readiness_score,
                semantic_alignment_score=analysis.semantic_alignment_score,
                missing_mandatory_count=missing_mandatory,
            )
        )
    summaries.sort(
        key=lambda x: (x.readiness_score, x.verified_readiness_score, x.semantic_alignment_score),
        reverse=True,
    )
    return summaries
