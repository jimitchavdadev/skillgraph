# Defect Register — SkillGraph

| ID | Description | Severity | Affected Feature | Root Cause | Reproduction Steps | Fix Applied | Verification Test | Status |
|---|---|---|---|---|---|---|---|---|
| SKG-001 | Public `POST /api/v1/auth/register` accepted `role="admin"` / `"assessor"` | P0 | Auth Registration | `AuthService.register` assigned `role=payload.role` | `POST /auth/register` with `role: "admin"` | Hardcoded `role="learner"` in `AuthService.register` | `test_auth.py::test_public_registration_cannot_escalate_to_admin` | Fixed |
| SKG-002 | Missing `docker-compose.host.yml` for veth-restricted Docker hosts | P2 | Local Infrastructure | Default bridge networking | `docker compose up` | Added `docker-compose.host.yml` for Postgres & Neo4j | Live `docker compose` + E2E | Fixed |
| SKG-003 | `skillgraph.spec.ts` matched hidden mobile navbar link on desktop (`1280x800`) | P2 | E2E Suite | `getByText("SkillGraph").first()` matched `md:hidden` link | Run `playwright test` | Updated locator to `.locator("visible=true")` + added responsive/error assertions | `playwright test` (`1 passed`) | Fixed |
| SKG-004 | Local `backend/.venv` had stale hardcoded shebang after folder move | P3 | Developer Env | Python venv created before directory rename | Run `.venv/bin/pytest` | Documented clean venv recreation in `TESTING.md` | `/tmp/skillgraph-venv/bin/pytest` (`13 passed`) | Fixed |
