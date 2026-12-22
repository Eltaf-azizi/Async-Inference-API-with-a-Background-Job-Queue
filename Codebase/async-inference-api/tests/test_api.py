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


def test_create_job_empty_text_rejected(client):
    r = client.post("/jobs", json={"text": ""})
    assert r.status_code == 422


def test_create_job_missing_text_rejected(client):
    r = client.post("/jobs", json={})
    assert r.status_code == 422


def test_status_unknown_job_returns_404(client):
    r = client.get("/jobs/does-not-exist")
    assert r.status_code == 404


def test_status_reflects_queued(client):
    r = client.post("/jobs", json={"text": "hi"})
    job_id = r.json()["job_id"]
    r = client.get(f"/jobs/{job_id}")
    assert r.status_code == 200
    assert r.json()["status"] == "queued"


def test_result_not_ready_returns_409(client):
    r = client.post("/jobs", json={"text": "hello"})
    job_id = r.json()["job_id"]
    r = client.get(f"/jobs/{job_id}/result")
    assert r.status_code == 409