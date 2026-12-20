"""Skill taxonomy CRUD and prerequisite DAG cycle-prevention tests."""


async def _login(client, email: str, password: str) -> str:
    resp = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    return resp.json()["access_token"]


async def test_list_and_filter_seeded_skills(client):
    all_resp = await client.get("/api/v1/skills")
    assert all_resp.status_code == 200
    assert len(all_resp.json()) >= 14

    filtered = await client.get("/api/v1/skills?search=FastAPI")
    assert filtered.status_code == 200
    assert any(s["slug"] == "fastapi-apis" for s in filtered.json())


async def test_admin_can_create_skill_and_prevent_dag_cycle(client):
    admin_token = await _login(client, "jordan.admin@skillgraph.dev", "Admin123!")
    headers = {"Authorization": f"Bearer {admin_token}"}

    created = await client.post(
        "/api/v1/skills",
        headers=headers,
        json={
            "slug": "rust-systems",
            "name": "Rust Systems Programming",
            "category": "Programming",
            "domain": "Backend & ML",
            "difficulty_level": 4,
            "estimated_hours": 32,
            "description": "Memory-safe systems engineering with ownership and Tokio async.",
            "tags": ["rust", "systems", "tokio"],
            "rubric_criteria": ["Lifetimes", "Zero-copy I/O"],
        },
    )
    assert created.status_code == 201
    rust_id = created.json()["id"]

    graph = (await client.get("/api/v1/graph")).json()
    by_slug = {n["slug"]: n["id"] for n in graph["nodes"]}
    py_id = by_slug["python-core"]
    mlops_id = by_slug["mlops-serving"]

    edge_ok = await client.post(
        "/api/v1/graph/prerequisites",
        headers=headers,
        json={
            "source_skill_id": py_id,
            "target_skill_id": rust_id,
            "required_level": 2,
            "rationale": "Systems concepts build on foundational programming.",
        },
    )
    assert edge_ok.status_code == 201

    # Reverse edge mlops-serving -> python-core must be rejected (would form a cycle!)
    cycle_resp = await client.post(
        "/api/v1/graph/prerequisites",
        headers=headers,
        json={
            "source_skill_id": mlops_id,
            "target_skill_id": py_id,
            "required_level": 3,
            "rationale": "Invalid cycle test",
        },
    )
    assert cycle_resp.status_code == 422
    assert "cycle" in cycle_resp.json()["detail"].lower()


async def test_learner_cannot_create_skill(client):
    learner_token = await _login(client, "maya.learner@skillgraph.dev", "Learner123!")
    resp = await client.post(
        "/api/v1/skills",
        headers={"Authorization": f"Bearer {learner_token}"},
        json={
            "slug": "unauthorized-skill",
            "name": "Unauthorized Skill",
            "category": "Test",
            "domain": "Test",
            "difficulty_level": 1,
            "estimated_hours": 10,
            "description": "Should fail with 403 Forbidden for learner.",
        },
    )
    assert resp.status_code == 403
