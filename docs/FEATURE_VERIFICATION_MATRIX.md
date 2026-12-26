# Feature Verification Matrix — SkillGraph

| Feature | Requirement | UI | Backend | Database | Tests | Verification | Result | Evidence | Remediation |
|---|---|---|---|---|---|---|---|---|---|
| Authentication & RBAC | JWT login, learner-only registration, role guards | `/login`, `auth-context.tsx` | `auth.py`, `auth_service.py`, `deps.py` | `users` | `test_auth.py`, `skillgraph.spec.ts` | Pytest (5/5) + E2E | Pass | `admin` escalation returns `learner` | Forced `role="learner"` in `AuthService.register` |
| Skill Taxonomy & Neo4j DAG | CRUD skills & cycle-checked `PREREQUISITE_OF` edges | `/taxonomy`, `/graph`, `PrerequisiteDag.tsx` | `skills.py`, `graph.py`, `skill_service.py` | PostgreSQL + Neo4j 5 | `test_skills_and_graph.py`, `skillgraph.spec.ts` | Pytest (3/3) + E2E | Pass | Cycle `422` & SVG DAG verified | Verified |
| Evidence & Assessor Review | Learner evidence submission & assessor verification | `/evidence`, `EvidenceForm.tsx`, `AssessorQueue.tsx` | `evidence.py`, `evidence_service.py` | `evidence_submissions` | `test_evidence_workflow.py` | Pytest (2/2) | Pass | Validation & review verified | Verified |
| Gap Analysis & Role-Fit | Pandas weighted readiness + TF-IDF semantic alignment | `/gap-analysis`, `/roles`, `GapRadarChart.tsx` | `analytics.py`, `gap_engine.py`, `semantic_fit.py` | `role_profiles`, `role_skill_requirements` | `test_gap_engine.py`, `skillgraph.spec.ts` | Pytest + E2E | Pass | Readiness & radar chart visible | Verified |
| Topological Learning Paths | Ordered study roadmap + persisted step completion | `/learning-paths`, `LearningPathTimeline.tsx` | `analytics.py`, `path_planner.py` | `learning_plans` | `test_learning_path.py`, `skillgraph.spec.ts` | Pytest + E2E | Pass | `Saved Roadmaps` persisted | Verified |
