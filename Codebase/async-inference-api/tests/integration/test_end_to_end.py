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
