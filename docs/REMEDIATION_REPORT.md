# Remediation Report — SkillGraph

- Fixed `P0` privilege escalation in `backend/app/services/auth_service.py` so public registration always assigns `role="learner"`.
- Added regression test `test_public_registration_cannot_escalate_to_admin` in `backend/tests/test_auth.py`.
- Added `docker-compose.host.yml` for host-mode PostgreSQL (`5411`) and Neo4j (`7474`/`7687`).
- Updated `frontend/playwright.config.ts` and `frontend/e2e/skillgraph.spec.ts` to verify visible elements, zero console/page errors, and zero horizontal overflow across desktop, tablet, and mobile viewports.
- **Post-Remediation Verification:** Pytest `13/13` passed, Vitest `4/4` passed, `next build` passed, Playwright E2E `1/1` passed (`2.9s`).
