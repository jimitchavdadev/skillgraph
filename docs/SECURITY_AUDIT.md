# Security Audit — SkillGraph

- **Privilege Escalation Fixed:** Public `/api/v1/auth/register` now enforces `role="learner"`.
- **RBAC & Auth:** JWT HS256 with `get_current_user` and `require_roles(...)`; learners cannot view other learners' evidence or access `/auth/learners` (`403`).
- **Rate Limiting:** `SlidingWindowLimiter` (`120 req/min` per IP) applied globally to `/api/v1` router.
- **SQL & Cypher Injection:** Parameterized SQLAlchemy queries and parameterized Neo4j Cypher queries.
- **Remaining Recommendations:** Rotate `SECRET_KEY` and disable `AUTO_SEED_DEMO` in production; use Redis-backed rate limiting for multi-worker deployments.
