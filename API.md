# API Reference — SkillGraph (`/api/v1`)

- `GET /health` — PostgreSQL and Neo4j connectivity check.
- `POST /auth/register`, `POST /auth/login`, `GET /auth/me`, `GET /auth/learners` (Assessor/Admin).
- `GET /skills`, `POST /skills` (Admin/Assessor), `PATCH /skills/{id}`, `DELETE /skills/{id}` (Admin).
- `GET /graph`, `POST /graph/prerequisites` (cycle-checked), `DELETE /graph/prerequisites`.
- `GET /evidence`, `POST /evidence` (Learner), `POST /evidence/{id}/review` (Assessor/Admin).
- `GET /roles`, `POST /roles` (Admin/Assessor).
- `GET /analytics/gap-analysis/{role_id}`, `GET /analytics/role-fit`, `GET /analytics/learning-path/{role_id}`, `POST /analytics/learning-plans/{role_id}`, `GET /analytics/learning-plans`, `POST /analytics/learning-plans/{plan_id}/toggle/{skill_id}`.
