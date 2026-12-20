"""Topological learning-path generation and saved plan tracking tests."""


async def _login(client, email: str, password: str) -> str:
    resp = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    return resp.json()["access_token"]


async def test_learning_path_respects_prerequisites_and_persists_plan(client):
    token = await _login(client, "maya.learner@skillgraph.dev", "Learner123!")
    headers = {"Authorization": f"Bearer {token}"}

    roles = (await client.get("/api/v1/roles")).json()
    ml_role = next(r for r in roles if r["slug"] == "senior-ml-platform-engineer")

    path_resp = await client.get(
        f"/api/v1/analytics/learning-path/{ml_role['id']}", headers=headers
    )
    assert path_resp.status_code == 200
    path = path_resp.json()
    assert path["total_steps"] >= 3
    assert path["total_estimated_hours"] > 0

    slug_order = [s["skill_slug"] for s in path["steps"]]
    assert "mlops-serving" in slug_order
    if "kubernetes-ops" in slug_order:
        assert slug_order.index("kubernetes-ops") < slug_order.index("mlops-serving")
    if "ml-fundamentals" in slug_order:
        assert slug_order.index("ml-fundamentals") < slug_order.index("mlops-serving")

    saved = await client.post(
        f"/api/v1/analytics/learning-plans/{ml_role['id']}", headers=headers
    )
    assert saved.status_code == 201
    plan = saved.json()
    first_skill = plan["steps"][0]["skill_id"]

    toggled = await client.post(
        f"/api/v1/analytics/learning-plans/{plan['id']}/toggle/{first_skill}",
        headers=headers,
    )
    assert toggled.status_code == 200
    assert first_skill in toggled.json()["completed_skill_ids"]
