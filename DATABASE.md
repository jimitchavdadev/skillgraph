# Database Design — SkillGraph

## PostgreSQL Tables (`001_initial_schema`)

- `users`: `id`, `email` (unique), `full_name`, `hashed_password`, `role` (`learner|assessor|admin`), `title`, `is_active`, `created_at`
- `skills`: `id`, `slug` (unique), `name`, `category`, `domain`, `difficulty_level`, `estimated_hours`, `description`, `tags` (JSON), `rubric_criteria` (JSON)
- `skill_evidence`: `id`, `learner_id` (FK), `skill_id` (FK), `self_level`, `verified_level`, `status` (`pending|verified|needs_revision`), `summary`, `artifact_url`, `hours_practiced`, `assessor_id` (FK), `assessor_notes`, `reviewed_at`
- `role_profiles`: `id`, `slug` (unique), `title`, `department`, `seniority`, `description`, `created_by`
- `role_skill_requirements`: `id`, `role_profile_id` (FK), `skill_id` (FK), `required_level`, `weight`, `is_mandatory`
- `learning_plans`: `id`, `learner_id` (FK), `role_profile_id` (FK), `title`, `steps` (JSON), `completed_skill_ids` (JSON)

## Neo4j Graph Schema

- Node: `(:Skill {id, slug, name, category, domain, difficulty_level})` with unique constraint on `s.id`.
- Relationship: `(:Skill)-[:PREREQUISITE_OF {required_level, rationale}]->(:Skill)`.
