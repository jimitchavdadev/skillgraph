# Codebase Guide — SkillGraph: Skills Intelligence Platform (E01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **109**

```text
.dockerignore
.env.example
.gitignore
API.md
CHANGELOG.md
DATABASE.md
DECISIONS.md
DEPLOYMENT.md
DEVELOPMENT.md
PROJECT_STATUS.md
README.md
ROADMAP.md
SYSTEM_DESIGN.md
TESTING.md
docker-compose.yml
backend/Dockerfile
backend/alembic.ini
backend/pyproject.toml
backend/requirements-dev.txt
backend/requirements.txt
backend/alembic/env.py
backend/alembic/versions/001_initial_schema.py
backend/app/__init__.py
backend/app/main.py
backend/app/api/__init__.py
backend/app/api/deps.py
backend/app/api/v1/__init__.py
backend/app/api/v1/analytics.py
backend/app/api/v1/auth.py
backend/app/api/v1/evidence.py
backend/app/api/v1/graph.py
backend/app/api/v1/health.py
backend/app/api/v1/roles.py
backend/app/api/v1/router.py
backend/app/api/v1/skills.py
backend/app/core/__init__.py
backend/app/core/config.py
backend/app/core/database.py
backend/app/core/logging.py
backend/app/core/neo4j_client.py
backend/app/core/rate_limit.py
backend/app/core/security.py
backend/app/models/__init__.py
backend/app/models/evidence.py
backend/app/models/learning_plan.py
backend/app/models/role_profile.py
backend/app/models/skill.py
backend/app/models/user.py
backend/app/repositories/__init__.py
backend/app/repositories/evidence_repo.py
backend/app/repositories/graph_repo.py
backend/app/repositories/role_repo.py
backend/app/repositories/skill_repo.py
backend/app/repositories/user_repo.py
backend/app/schemas/__init__.py
backend/app/schemas/analytics.py
backend/app/schemas/auth.py
backend/app/schemas/evidence.py
backend/app/schemas/role_profile.py
backend/app/schemas/skill.py
backend/app/services/__init__.py
backend/app/services/auth_service.py
backend/app/services/evidence_service.py
backend/app/services/gap_engine.py
backend/app/services/path_planner.py
backend/app/services/seed_data.py
backend/app/services/seed_service.py
backend/app/services/semantic_fit.py
backend/app/services/skill_service.py
backend/tests/conftest.py
backend/tests/test_auth.py
backend/tests/test_evidence_workflow.py
backend/tests/test_gap_engine.py
backend/tests/test_health.py
backend/tests/test_learning_path.py
backend/tests/test_skills_and_graph.py
frontend/Dockerfile
frontend/next-env.d.ts
frontend/next.config.ts
frontend/package-lock.json
... (29 more files)
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- `frontend/src/app/page.tsx`
- `frontend/src/app/evidence/page.tsx`
- `frontend/src/app/gap-analysis/page.tsx`
- `frontend/src/app/graph/page.tsx`
- `frontend/src/app/learning-paths/page.tsx`
- `frontend/src/app/login/page.tsx`
- `frontend/src/app/roles/page.tsx`
- `frontend/src/app/taxonomy/page.tsx`
- **Test suites:**
- `backend/tests/conftest.py`
- `backend/tests/test_auth.py`
- `backend/tests/test_evidence_workflow.py`
- `backend/tests/test_gap_engine.py`
- `backend/tests/test_health.py`
- `backend/tests/test_learning_path.py`
- `backend/tests/test_skills_and_graph.py`
- `frontend/e2e/skillgraph.spec.ts`
- `frontend/src/__tests__/components.test.tsx`

## 3. Dependency Management
- **Backend packages:** PyJWT, alembic, asyncpg, email-validator, fastapi, neo4j, pandas, pwdlib[argon2], pydantic-settings, python-multipart, scikit-learn, sqlalchemy[asyncio], uvicorn[standard]
- **Frontend packages:** @playwright/test, @tailwindcss/postcss, @testing-library/jest-dom, @testing-library/react, @types/node, @types/react, @types/react-dom, @vitejs/plugin-react, jsdom, lucide-react, next, react, react-dom, tailwindcss, typescript, vitest
