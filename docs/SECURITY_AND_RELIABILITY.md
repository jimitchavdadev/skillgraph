# Security and Reliability — SkillGraph: Skills Intelligence Platform (E01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Input Validation & Data Protection
- Server-side validation enforces required fields and numeric/domain bounds on write endpoints.
- Parameterized SQL / ORM queries prevent SQL injection.
- Environment configuration is separated into `.env` (gitignored) and `.env.example`.

## 2. Environment Variables Referenced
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

## 3. Reliability & Known Limitations
- Local development uses containerized databases via `docker-compose.yml` and `docker-compose.host.yml`.
- Production hardening (TLS termination, secret vault integration, external SSO) is `PLANNED` unless explicitly configured in the project's auth module.
