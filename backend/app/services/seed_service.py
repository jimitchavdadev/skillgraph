"""Idempotent local demo database and Neo4j graph seeding service."""

from datetime import datetime, timezone
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import hash_password
from app.models.evidence import SkillEvidence
from app.models.role_profile import RoleProfile, RoleSkillRequirement
from app.models.skill import Skill
from app.models.user import User
from app.repositories.graph_repo import GraphStoreProtocol
from app.services.seed_data import DEMO_USERS, SEED_EDGES, SEED_ROLES, SEED_SKILLS

logger = logging.getLogger(__name__)


async def seed_demo_data(db: AsyncSession, graph: GraphStoreProtocol) -> None:
    """Populate realistic skills, DAG edges, roles, and sample evidence once."""
    existing = await db.execute(select(Skill).limit(1))
    if existing.scalar_one_or_none() is not None:
        return

    users_by_email: dict[str, User] = {}
    for email, full_name, password, role, title in DEMO_USERS:
        user = User(
            email=email,
            full_name=full_name,
            hashed_password=hash_password(password),
            role=role,
            title=title,
        )
        db.add(user)
        users_by_email[email] = user
    await db.flush()

    skills_by_slug: dict[str, Skill] = {}
    for slug, name, cat, dom, diff, hrs, desc, tags, rubric in SEED_SKILLS:
        skill = Skill(
            slug=slug,
            name=name,
            category=cat,
            domain=dom,
            difficulty_level=diff,
            estimated_hours=hrs,
            description=desc,
            tags=tags,
            rubric_criteria=rubric,
        )
        db.add(skill)
        skills_by_slug[slug] = skill
    await db.flush()

    for skill in skills_by_slug.values():
        await graph.upsert_skill(skill)

    for src_slug, tgt_slug, req_lvl, rationale in SEED_EDGES:
        await graph.add_edge(
            skills_by_slug[src_slug].id,
            skills_by_slug[tgt_slug].id,
            req_lvl,
            rationale,
        )

    admin = users_by_email["jordan.admin@skillgraph.dev"]
    for slug, title, dept, seniority, desc, reqs in SEED_ROLES:
        role_obj = RoleProfile(
            slug=slug,
            title=title,
            department=dept,
            seniority=seniority,
            description=desc,
            created_by=admin.id,
        )
        for skill_slug, req_lvl, weight, mandatory in reqs:
            role_obj.requirements.append(
                RoleSkillRequirement(
                    skill_id=skills_by_slug[skill_slug].id,
                    required_level=req_lvl,
                    weight=weight,
                    is_mandatory=mandatory,
                )
            )
        db.add(role_obj)

    learner = users_by_email["maya.learner@skillgraph.dev"]
    assessor = users_by_email["alex.assessor@skillgraph.dev"]
    now = datetime.now(timezone.utc)
    demo_evidence = [
        ("python-core", 4, 4, "verified", 140,
         "Built async FastAPI microservices with strict mypy typing and 92% pytest coverage.",
         "https://github.com/example/python-async-kit",
         "Strong typing discipline and solid async error handling verified."),
        ("sql-relational", 3, 3, "verified", 85,
         "Designed normalized PostgreSQL schemas with Alembic migrations and composite indexes.",
         "https://github.com/example/pg-schema-lab",
         "Verified query plan optimization and migration safety."),
        ("docker-containers", 3, 3, "verified", 60,
         "Authored multi-stage non-root Dockerfiles and Compose healthchecks.",
         "https://github.com/example/container-hardening",
         "Confirmed multi-stage slim runtime patterns."),
        ("linear-algebra-stats", 3, None, "pending", 45,
         "Completed matrix decomposition and hypothesis testing notebooks for A/B experiments.",
         "https://github.com/example/stats-notebooks",
         None),
        ("fastapi-apis", 3, 3, "verified", 70,
         "Implemented JWT RBAC endpoints with Pydantic v2 validation and rate limiting.",
         "https://github.com/example/fastapi-rbac",
         "Clean dependency injection and negative test coverage verified."),
        ("ml-fundamentals", 2, None, "pending", 50,
         "Trained scikit-learn classification pipelines with stratified k-fold validation.",
         "https://github.com/example/sklearn-pipelines",
         None),
    ]
    for slug, self_lvl, ver_lvl, status_val, hrs, summary, url, notes in demo_evidence:
        db.add(
            SkillEvidence(
                learner_id=learner.id,
                skill_id=skills_by_slug[slug].id,
                self_level=self_lvl,
                verified_level=ver_lvl,
                status=status_val,
                summary=summary,
                artifact_url=url,
                hours_practiced=hrs,
                assessor_id=assessor.id if status_val == "verified" else None,
                assessor_notes=notes,
                reviewed_at=now if status_val == "verified" else None,
            )
        )

    await db.commit()
    logger.info("Seeded SkillGraph demo taxonomy, Neo4j DAG, role profiles, and evidence.")
