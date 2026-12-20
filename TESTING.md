# Testing & QA — SkillGraph

## Backend (`pytest`)

```bash
cd backend && .venv/bin/pytest -v
```

Verified: **12/12 tests passing** covering health, auth/RBAC, taxonomy CRUD, DAG cycle prevention, evidence submission/review, Pandas/scikit-learn gap analysis, and topological learning paths.

## Frontend (`vitest` & `next build`)

```bash
cd frontend && npm test && npm run build
```

Verified: **4/4 Vitest component tests passing** and clean Next.js 15 production build.

## End-to-End (`playwright`)

```bash
cd frontend && npm run test:e2e
```
