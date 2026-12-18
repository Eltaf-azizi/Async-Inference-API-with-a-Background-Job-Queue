"""Locust harness for realistic HTTP load.

Run headless:
    locust -f scripts/locustfile.py --host http://localhost:8000 \\
           --headless -u 50 -r 10 -t 2m
"""

import time

from locust import HttpUser, between, task


class InferenceUser(HttpUser):
    wait_time = between(0.1, 0.5)
    