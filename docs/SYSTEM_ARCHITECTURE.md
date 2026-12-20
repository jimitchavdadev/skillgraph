# System Architecture — SkillGraph: Skills Intelligence Platform (E01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Architectural Style
SkillGraph: Skills Intelligence Platform follows a decoupled client-server architecture with a dedicated API backend, persistent datastore(s), and an interactive frontend client.

## 2. High-Level Architecture Diagram
```mermaid
flowchart LR
    User["User / Operator"] --> UI["Frontend Client (@playwright/test, @tailwindcss/postcss, @testing-library/jest-dom)"]
    UI -->|HTTP / JSON| API["Backend Service (PyJWT, alembic, asyncpg)"]
    API --> DB["Data Store (neo4j:5-community-bullseye, postgres:16-alpine)"]
```

## 3. Component Responsibilities
- **Frontend:** Located in `frontend/src/app/page.tsx, frontend/src/app/evidence/page.tsx, frontend/src/app/gap-analysis/page.tsx, frontend/src/app/graph/page.tsx, frontend/src/app/learning-paths/page.tsx`, handles user workflows, forms, and live API state rendering.
- **Backend API:** Exposes REST/HTTP endpoints (16 detected) and executes domain logic.
- **Database & Infrastructure:** Provisioned via `docker-compose.yml` (neo4j:5-community-bullseye, postgres:16-alpine).

## 4. Error Handling & Recovery
- Input validation errors return HTTP `400` / `422` JSON responses.
- Database schema initialization is idempotent on startup or migration execution.
