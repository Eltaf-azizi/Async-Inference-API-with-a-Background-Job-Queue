"""HTTP contract tests for the FastAPI layer."""


def test_health_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ready_returns_503_without_workers(client):
    # No worker running in unit tests → readiness returns 503.
    r = client.get("/health/ready")
    assert r.status_code == 503
    assert "workers" in r.json()["detail"].lower()


def test_create_job_returns_202(client):
    r = client.post("/jobs", json={"text": "I love this"})
    assert r.status_code == 202
    body = r.json()
    assert "job_id" in body
    assert body["status"] == "queued"

