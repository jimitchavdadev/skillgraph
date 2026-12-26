# Testing & QA — SkillGraph

## Backend (`pytest`)

```bash
cd backend && PYTHONPATH=. /tmp/skillgraph-venv/bin/pytest -v
```

Verified: **13/13 tests passing** covering health, auth/RBAC, registration privilege-escalation prevention, taxonomy CRUD, DAG cycle prevention, evidence submission/review, Pandas/scikit-learn gap analysis, and topological learning paths.

## Frontend (`vitest` & `next build`)

```bash
cd frontend && npm test -- --pool=vmThreads && npm run build
```

Verified: **4/4 Vitest component tests passing** and clean Next.js 15 production build.

## End-to-End (`playwright`)

```bash
cd frontend && npx playwright test --reporter=list
```

Verified: **1/1 Playwright E2E test passing** against live FastAPI (`8101`), Next.js (`3101`), PostgreSQL (`5411`), and Neo4j (`7474`/`7687`), including desktop/tablet/mobile viewport checks.
