# System Design — SkillGraph

## Architecture Overview

SkillGraph uses a polyglot persistence architecture:

- **PostgreSQL 16** stores transactional entities: `users`, `skills`, `skill_evidence`, `role_profiles`, `role_skill_requirements`, and `learning_plans`.
- **Neo4j 5** stores `(:Skill)-[:PREREQUISITE_OF]->(:Skill)` edges and enforces DAG acyclicity via Cypher path checks before edge insertion.
- **FastAPI** exposes `/api/v1/*` REST endpoints with sliding-window rate limiting, Argon2 password hashing, HS256 JWT authentication, and RBAC guards.
- **Analytics Engine**:
  - `gap_engine.py` constructs a Pandas DataFrame of role requirements, computes weighted readiness & assessor-verified readiness, detects prerequisite blockers, and computes TF-IDF cosine similarity via `scikit-learn`.
  - `path_planner.py` performs BFS backward closure over unmet prerequisites followed by Kahn's topological sort to emit phased learning steps.
- **Next.js 15 Frontend**: App Router SPA/SSR client consuming `/api/v1/*` with an interactive SVG prerequisite DAG visualizer.
