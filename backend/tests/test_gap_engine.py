"""Pandas/scikit-learn gap analysis and role-fit ranking tests."""


async def _login(client, email: str, password: str) -> str:
    resp = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    return resp.json()["access_token"]


async def test_gap_analysis_and_role_fit_for_seeded_learner(client):
    token = await _login(client, "maya.learner@skillgraph.dev", "Learner123!")
    headers = {"Authorization": f"Bearer {token}"}

    roles = (await client.get("/api/v1/roles")).json()
    assert len(roles) >= 3
    ml_role = next(r for r in roles if r["slug"] == "senior-ml-platform-engineer")

    gap_resp = await client.get(
        f"/api/v1/analytics/gap-analysis/{ml_role['id']}", headers=headers
    )
    assert gap_resp.status_code == 200
    gap = gap_resp.json()
    assert 0.0 < gap["readiness_score"] < 100.0
    assert gap["verified_readiness_score"] <= gap["readiness_score"]
    assert gap["semantic_alignment_score"] > 0.0
    assert len(gap["items"]) == len(ml_role["requirements"])

    # mlops-serving should report blocked or gap because kubernetes-ops & ml-fundamentals are unattained
    mlops_item = next(i for i in gap["items"] if i["skill_slug"] == "mlops-serving")
    assert mlops_item["gap"] == 4
    assert len(mlops_item["blocked_by_prerequisites"]) >= 1

    fit_resp = await client.get("/api/v1/analytics/role-fit", headers=headers)
    assert fit_resp.status_code == 200
    fits = fit_resp.json()
    assert len(fits) == len(roles)
    assert fits[0]["readiness_score"] >= fits[-1]["readiness_score"]
