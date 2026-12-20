# Architectural Decisions — SkillGraph

- **ADR-001: Polyglot PostgreSQL + Neo4j**: PostgreSQL handles ACID transactional evidence and role profiles, while Neo4j enforces DAG acyclicity and prerequisite traversals.
- **ADR-002: Custom SVG DAG Renderer**: Chosen over heavy graph canvas libraries to keep bundle size small, keyboard-accessible, and deterministic in SSR/testing.
- **ADR-003: TF-IDF Cosine Similarity**: Provides fast, deterministic, offline-capable semantic alignment between learner skills and role descriptions without external LLM API dependencies.
