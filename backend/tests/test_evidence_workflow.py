"""Learner evidence submission and assessor verification workflow tests."""


async def _login(client, email: str, password: str) -> str:
    resp = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    return resp.json()["access_token"]


async def test_learner_submit_and_assessor_verify_evidence(client):
    learner_token = await _login(client, "maya.learner@skillgraph.dev", "Learner123!")
    assessor_token = await _login(client, "alex.assessor@skillgraph.dev", "Assessor123!")

    skills = (await client.get("/api/v1/skills")).json()
    k8s = next(s for s in skills if s["slug"] == "kubernetes-ops")

    submit_resp = await client.post(
        "/api/v1/evidence",
        headers={"Authorization": f"Bearer {learner_token}"},
        json={
            "skill_id": k8s["id"],
            "self_level": 3,
            "summary": "Deployed multi-replica inference service on Kubernetes with HPA and probes.",
            "artifact_url": "https://github.com/example/k8s-hpa-demo",
            "hours_practiced": 38,
        },
    )
    assert submit_resp.status_code == 201
    ev = submit_resp.json()
    assert ev["status"] == "pending"

    # Learner cannot verify their own or others' evidence
    forbidden = await client.post(
        f"/api/v1/evidence/{ev['id']}/review",
        headers={"Authorization": f"Bearer {learner_token}"},
        json={
            "status": "verified",
            "verified_level": 4,
            "assessor_notes": "Self approval attempt",
        },
    )
    assert forbidden.status_code == 403

    # Assessor approves with verified level 3
    review_resp = await client.post(
        f"/api/v1/evidence/{ev['id']}/review",
        headers={"Authorization": f"Bearer {assessor_token}"},
        json={
            "status": "verified",
            "verified_level": 3,
            "assessor_notes": "HPA manifests and liveness probes verified cleanly.",
        },
    )
    assert review_resp.status_code == 200
    reviewed = review_resp.json()
    assert reviewed["status"] == "verified"
    assert reviewed["verified_level"] == 3


async def test_verify_without_level_fails_validation(client):
    assessor_token = await _login(client, "alex.assessor@skillgraph.dev", "Assessor123!")
    pending = (
        await client.get(
            "/api/v1/evidence?status=pending",
            headers={"Authorization": f"Bearer {assessor_token}"},
        )
    ).json()
    assert len(pending) >= 1

    bad_review = await client.post(
        f"/api/v1/evidence/{pending[0]['id']}/review",
        headers={"Authorization": f"Bearer {assessor_token}"},
        json={
            "status": "verified",
            "assessor_notes": "Missing verified_level should return 422.",
        },
    )
    assert bad_review.status_code == 422
