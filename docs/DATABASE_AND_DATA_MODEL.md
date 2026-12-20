# Database and Data Model — SkillGraph: Skills Intelligence Platform (E01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Database Technology
- Infrastructure images: neo4j:5-community-bullseye, postgres:16-alpine

## 2. Detected Entities / Tables
- `skill_evidence`
- `learning_plans`
- `role_profiles`
- `role_skill_requirements`
- `skills`
- `users`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    skill_evidence {
        int id PK
    }
    learning_plans {
        int id PK
    }
    role_profiles {
        int id PK
    }
    role_skill_requirements {
        int id PK
    }
    skills {
        int id PK
    }
    users {
        int id PK
    }
```

## 4. Migrations & Seed Data
- Schema creation and seed data are executed during service startup or via project migration commands documented in `DEVELOPMENT_AND_SETUP.md`.
