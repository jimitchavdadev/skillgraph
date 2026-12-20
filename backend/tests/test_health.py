"""Tests for health and readiness endpoints."""


async def test_health_endpoint_reports_status(client):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["postgres"] == "up"
    assert body["status"] in {"healthy", "degraded"}
