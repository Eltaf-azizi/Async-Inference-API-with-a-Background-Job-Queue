"""Shared pytest fixtures.

A real Redis instance is expected at REDIS_URL (default localhost:6379).
The fixture skips automatically if Redis is not reachable, so unit tests
still run in environments without Redis.
"""

import os

# Must be set before any import that reads settings.
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

from unittest.mock import MagicMock  # noqa: E402

import pytest  # noqa: E402
import redis  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

REDIS_URL = os.environ["REDIS_URL"]



@pytest.fixture()
def mock_pipeline(monkeypatch):
    """Patch worker.tasks.get_pipeline so no real model is loaded."""
    import worker.tasks as tasks_mod

    fake_pipe = MagicMock(return_value=[{"label": "POSITIVE", "score": 0.99}])
    monkeypatch.setattr(tasks_mod, "get_pipeline", lambda: fake_pipe)
    return fake_pipe