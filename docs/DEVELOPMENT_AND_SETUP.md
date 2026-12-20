# Development and Setup — SkillGraph: Skills Intelligence Platform (E01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Environment Variables (`.env.example`)
- `APP_ENV`
- `APP_NAME`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `POSTGRES_PORT`
- `DATABASE_URL`
- `NEO4J_URI`
- `NEO4J_USERNAME`
- `NEO4J_PASSWORD`
- `NEO4J_DATABASE`
- `NEO4J_HTTP_PORT`
- `NEO4J_BOLT_PORT`
- `BACKEND_PORT`
- `FRONTEND_PORT`
- `CORS_ORIGINS`
- `NEXT_PUBLIC_API_URL`
- `AUTO_SEED_DEMO`

## 2. Setup Instructions (from `README.md`)
# SkillGraph — Skills Intelligence Platform

SkillGraph maps competencies, prerequisite DAGs, self and assessor-verified evidence, employer role profiles, and topological learning-path recommendations for learners and engineering organizations.

## Core Capabilities

- **Skill Taxonomy**: Categorized competencies with difficulty tiers (1–5), estimated hours, tags, and assessment rubrics.
- **Prerequisite DAG (Neo4j)**: Cycle-checked directed acyclic graph of `PREREQUISITE_OF` relationships with topological depth layout.
- **Self & Assessor Evidence Workflow**: Learners submit project artifacts and hours practiced; assessors verify competencies and assign verified levels.
- **Gap Analysis & Role-Fit (Pandas + scikit-learn)**: Weighted readiness scoring, prerequisite blocker detection, and TF-IDF cosine semantic alignment against employer role profiles.
- **Topological Learning-Path Planner**: Generates ordered study roadmaps resolving foundational prerequisites before target skills, with persisted progress tracking.

## Tech Stack

- **Frontend**: Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS v4, Lucide Icons
- **Backend**: FastAPI, Python, SQLAlchemy (Async), Alembic, Pydantic v2, Pandas, scikit-learn
- **Databases**: PostgreSQL 16 (relational state) & Neo4j 5 Community (prerequisite DAG)
- **Testing**: Pytest + pytest-asyncio (12 tests), Vitest + Testing Library (4 tests), Playwright E2E

## Quick Start

```bash
cp .env.example .env
docker compose up -d --build
```

- Frontend: `http://localhost:3101`
- Backend API & OpenAPI Docs: `http://localhost:8101/docs`
- Neo4j Browser: `http://localhost:7474`

### Seeded Demo Accounts (Local Evaluation)

| Role | Email | Password |
| :--- | :--- | :--- |
| Learner | `maya.learner@skillgraph.dev` | `Learner123!` |
| Assessor | `alex.assessor@skillgraph.dev` | `Assessor123!` |
| Admin | `jordan.admin@skillgraph.dev` | `Admin123!` |

