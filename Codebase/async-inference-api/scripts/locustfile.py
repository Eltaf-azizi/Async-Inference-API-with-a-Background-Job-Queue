"""Locust harness for realistic HTTP load.

Run headless:
    locust -f scripts/locustfile.py --host http://localhost:8000 \\
           --headless -u 50 -r 10 -t 2m
"""

import time

from locust import HttpUser, between, task


class InferenceUser(HttpUser):
    wait_time = between(0.1, 0.5)
    
    @task
    def submit_and_poll(self):
        payload = {"text": "Locust load test inference request"}
        with self.client.post("/jobs", json=payload, catch_response=True, name="/jobs") as resp:
            if resp.status_code != 202:
                resp.failure(f"Unexpected status {resp.status_code}")
                return
            job_id = resp.json()["job_id"]

        deadline = time.time() + 120
        while time.time() < deadline:
            with self.client.get(
                f"/jobs/{job_id}", catch_response=True, name="/jobs/{id}"
            ) as status_resp:
                status = status_resp.json().get("status")
                if status == "finished":
                    status_resp.success()
                    return
                if status == "failed":
                    status_resp.failure("Job failed")
                    return
            time.sleep(1)
        self.environment.events.request.fire(
            request_type="GET",
            name="/jobs/{id}-timeout",
            response_time=0,
            response_length=0,
            exception=TimeoutError("Job polling timed out"),
        )
        