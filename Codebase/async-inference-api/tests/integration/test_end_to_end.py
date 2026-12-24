"""Full flow: enqueue → real RQ worker thread → finished result."""

import threading

import pytest
from rq import Queue, Worker


@pytest.mark.integration
def test_full_job_flow(clean_redis, mock_pipeline):
    from api.config import settings

    queue = Queue(settings.queue_name, connection=clean_redis)

    job = queue.enqueue("worker.tasks.run_inference", "integration test")

    worker = Worker([queue], connection=clean_redis)
    thread = threading.Thread(
        target=worker.work,
        kwargs={"burst": True},
        daemon=True,
    )
    thread.start()
    thread.join(timeout=30)

    job.refresh()
    assert job.is_finished, f"Job status: {job.get_status()}"
    assert job.result["input"] == "integration test"
    assert job.result["prediction"][0]["label"] == "POSITIVE"


@pytest.mark.integration
def test_full_job_flow_via_api(client, mock_pipeline):
    """Enqueue via API, run worker thread, then poll the API for the result."""
    import threading

    from rq import Queue, Worker

    from api.config import settings

    r = client.post("/jobs", json={"text": "api integration test"})
    assert r.status_code == 202
    job_id = r.json()["job_id"]

    queue = Queue(settings.queue_name, connection=client.app.state.redis)
    worker = Worker([queue], connection=client.app.state.redis)
    thread = threading.Thread(
        target=worker.work,
        kwargs={"burst": True},
        daemon=True,
    )
    thread.start()
    thread.join(timeout=30)

    r = client.get(f"/jobs/{job_id}")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "finished"
    assert body["result"]["input"] == "api integration test"

    r = client.get(f"/jobs/{job_id}/result")
    assert r.status_code == 200
    assert r.json()["result"]["prediction"][0]["label"] == "POSITIVE"