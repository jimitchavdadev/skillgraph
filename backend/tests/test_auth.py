"""Authentication, registration, and RBAC boundary tests."""


async def test_login_with_seeded_learner_and_me(client):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "maya.learner@skillgraph.dev", "password": "Learner123!"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["user"]["role"] == "learner"
    token = data["access_token"]

    me_resp = await client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "maya.learner@skillgraph.dev"


async def test_login_invalid_password_returns_401(client):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "maya.learner@skillgraph.dev", "password": "WrongPassword!"},
    )
    assert resp.status_code == 401


async def test_register_duplicate_email_returns_409(client):
    payload = {
        "email": "new.learner@skillgraph.dev",
        "full_name": "New Learner",
        "password": "StrongPassword123!",
        "role": "learner",
        "title": "Engineer",
    }
    first = await client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201
    second = await client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409


async def test_learner_cannot_access_assessor_learner_directory(client):
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "maya.learner@skillgraph.dev", "password": "Learner123!"},
    )
    token = login.json()["access_token"]
    resp = await client.get(
        "/api/v1/auth/learners", headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 403


async def test_public_registration_cannot_escalate_to_admin(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "attacker@skillgraph.dev",
            "full_name": "Attacker User",
            "password": "Password123!",
            "role": "admin",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["user"]["role"] == "learner"
