# SkillGraph — Skills Intelligence Platform

SkillGraph maps technical competencies, Neo4j prerequisite DAGs, learner & assessor-verified evidence, employer role profiles, Pandas/scikit-learn gap analysis, and topological learning-path roadmaps.

![Next.js](https://img.shields.io/badge/Next.js-15.3-000000?logo=next.js&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Neo4j](https://img.shields.io/badge/Neo4j-5%20Community-008CC1?logo=neo4j&logoColor=white)
![scikit-learn](https://img.shields.io/badge/Pandas%20%2B%20scikit--learn-Analytics-F7931E)

## Table of Contents

- [Problem & Value Proposition](#problem--value-proposition)
- [Implemented Capabilities](#implemented-capabilities)
- [Screenshots & E2E Evidence](#screenshots--e2e-evidence)
- [System Architecture](#system-architecture)
- [Data Model & API](#data-model--api)
- [Authentication & Security](#authentication--security)
- [Project Structure](#project-structure)
- [Local Setup & Running](#local-setup--running)
- [Testing & Verification](#testing--verification)
- [Limitations & Roadmap](#limitations--roadmap)
- [Documentation Index](#documentation-index)

## Problem & Value Proposition

Flat skill checklists fail to capture prerequisite dependencies or distinguish self-reported claims from verified mastery. SkillGraph models prerequisite graphs in Neo4j with cycle detection, separates learner self-assessments from assessor-verified evidence in PostgreSQL, computes weighted readiness & TF-IDF role alignment with Pandas and scikit-learn, and generates topologically ordered study roadmaps.

## Implemented Capabilities

- **Skill Taxonomy**: Categorized competencies with difficulty tiers (1–5), estimated hours, tags, and assessment rubrics (`/taxonomy`).
- **Prerequisite DAG (Neo4j)**: Cycle-checked directed acyclic graph of `PREREQUISITE_OF` edges with interactive SVG visualization (`/graph`).
- **Self & Assessor Evidence Workflow**: Learners submit project artifacts and hours practiced; assessors review and assign verified mastery levels (`/evidence`).
- **Gap Analysis & Role-Fit**: Pandas weighted readiness scoring, prerequisite blocker detection, and TF-IDF cosine semantic alignment against employer role profiles (`/gap-analysis`, `/roles`).
- **Topological Learning-Path Planner**: Generates ordered study roadmaps resolving prerequisites before target skills, with persisted completion tracking (`/learning-paths`).

## Screenshots & E2E Evidence

| Screenshot | What It Demonstrates | Verification |
|---|---|---|
| `learning-paths-desktop.png` | Topologically ordered learning roadmap (`Cloud Security Engineer`, 5 steps, 132h) | `frontend/e2e/skillgraph.spec.ts` |
| `mobile-view.png` | Responsive mobile learning-path cards (`390x844`, zero horizontal overflow) | `frontend/e2e/skillgraph.spec.ts` |

### Desktop Topological Learning-Path Planner
![SkillGraph Learning Paths Desktop](docs/assets/screenshots/learning-paths-desktop.png)

### Responsive Mobile View (`390x844`)
![SkillGraph Mobile View](docs/assets/screenshots/mobile-view.png)

## System Architecture

```mermaid
flowchart LR
    U["Learner / Assessor / Admin"] --> FE["Next.js 15 App Router (3101)"]
    FE -->|REST + Bearer JWT| API["FastAPI + SlidingWindowLimiter (8101)"]
    API --> PG["PostgreSQL 16 + Alembic (5411)"]
    API --> N4J["Neo4j 5 Prerequisite DAG (7687)"]
    API --> ML["Pandas + scikit-learn Gap Engine"]
```

## Data Model & API

- **PostgreSQL (`backend/app/models/`)**: `User`, `Skill`, `EvidenceSubmission`, `RoleProfile`, `RoleSkillRequirement`, `LearningPlan` (managed with Alembic `001_initial_schema.py`).
- **Neo4j (`backend/app/repositories/graph_repo.py`)**: `Skill` nodes connected by `PREREQUISITE_OF` relationships with cycle prevention.
- **API Routers (`backend/app/api/v1/`)**: `/health`, `/auth` (`/register`, `/login`, `/me`, `/learners`), `/skills`, `/graph`, `/evidence`, `/roles`, `/analytics` (`/gap-analysis/{role_id}`, `/role-fit`, `/learning-path/{role_id}`, `/learning-plans`).

## Authentication & Security

- **Learner-Only Registration**: `AuthService.register()` enforces `role="learner"` regardless of request payload.
- **RBAC & Rate Limiting**: `require_roles(...)` guards assessor/admin endpoints; `SlidingWindowLimiter` (`120 req/min` per IP) protects `/api/v1`.
- **Parameterized Queries**: All SQLAlchemy and Neo4j Cypher queries are parameterized.

## Project Structure

```text
skillgraph/
├── backend/
│   ├── alembic/            # Alembic config & 001_initial_schema.py
│   ├── app/
│   │   ├── api/v1/         # auth, analytics, evidence, graph, health, roles, skills
│   │   ├── core/           # config, database, neo4j_client, rate_limit, security
│   │   ├── models/         # SQLAlchemy models
│   │   ├── repositories/   # Postgres & Neo4j repositories
│   │   ├── schemas/        # Pydantic v2 schemas
│   │   └── services/       # auth, evidence, gap_engine, path_planner, semantic_fit, skill
│   └── tests/              # 13 pytest specs
├── frontend/
│   ├── e2e/skillgraph.spec.ts
│   └── src/                # App Router pages, components/, lib/, __tests__/
├── docs/                   # Audit, security, quality & verification reports
├── docker-compose.yml
└── docker-compose.host.yml
```

## Local Setup & Running

1. **Start PostgreSQL (`5411`) and Neo4j (`7474`/`7687`)**:
   ```bash
   cp .env.example .env
   docker compose -f docker-compose.yml -f docker-compose.host.yml up -d postgres neo4j
   ```
2. **Run FastAPI Backend (`8101`)**:
   ```bash
   python3 -m venv /tmp/skillgraph-venv
   /tmp/skillgraph-venv/bin/pip install -r backend/requirements.txt -r backend/requirements-dev.txt
   set -a && source .env && set +a
   cd backend && /tmp/skillgraph-venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8101
   ```
3. **Build & Run Next.js Frontend (`3101`)**:
   ```bash
   cd frontend && npm install && npm run build && npm run start -- -p 3101 -H 127.0.0.1
   ```

### Seeded Demo Accounts (Local Evaluation)
- **Learner**: `maya.learner@skillgraph.dev` / `Learner123!`
- **Assessor**: `alex.assessor@skillgraph.dev` / `Assessor123!`
- **Admin**: `jordan.admin@skillgraph.dev` / `Admin123!`

## Testing & Verification

| Suite | Command | Verified Result |
|---|---|---|
| Backend Pytest | `cd backend && PYTHONPATH=. /tmp/skillgraph-venv/bin/pytest -v` | **13/13 passed** |
| Frontend Vitest & Build | `cd frontend && npm test -- --pool=vmThreads && npm run build` | **4/4 passed** & build succeeded |
| Playwright E2E (live stack) | `cd frontend && npx playwright test --reporter=list` | **1/1 passed** (`0` console/page errors) |

## Limitations & Roadmap

- **In-Memory Rate Limiter**: `SlidingWindowLimiter` is per-process; move to Redis-backed rate limiting for multi-worker deployments.
- **Production Hardening**: Rotate `SECRET_KEY` and disable `AUTO_SEED_DEMO` before production deployment.

## Documentation Index

- [AUDIT_REPORT.md](docs/AUDIT_REPORT.md) | [FEATURE_VERIFICATION_MATRIX.md](docs/FEATURE_VERIFICATION_MATRIX.md) | [DEFECT_REGISTER.md](docs/DEFECT_REGISTER.md)
- [E2E_TEST_REPORT.md](docs/E2E_TEST_REPORT.md) | [SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md) | [CODE_QUALITY_REPORT.md](docs/CODE_QUALITY_REPORT.md)
- [REMEDIATION_REPORT.md](docs/REMEDIATION_REPORT.md) | [FINAL_QUALITY_REPORT.md](docs/FINAL_QUALITY_REPORT.md) | [TESTING.md](TESTING.md)

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
