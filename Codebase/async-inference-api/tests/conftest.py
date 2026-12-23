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



@pytest.fixture(scope="session")
def redis_conn():
    conn = redis.from_url(REDIS_URL)
    try:
        conn.ping()
    except redis.ConnectionError:  # pragma: no cover
        pytest.skip(f"Redis unavailable at {REDIS_URL}")
    yield conn
    try:
        conn.flushdb()
    finally:
        conn.close()


@pytest.fixture()
def clean_redis(redis_conn):
    redis_conn.flushdb()
    return redis_conn


@pytest.fixture()
def client(clean_redis):
    from api.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture()
def queue(clean_redis):
    from rq import Queue

    from api.config import settings

    return Queue(settings.queue_name, connection=clean_redis)



@pytest.fixture()
def mock_pipeline(monkeypatch):
    """Patch worker.tasks.get_pipeline so no real model is loaded."""
    import worker.tasks as tasks_mod

    fake_pipe = MagicMock(return_value=[{"label": "POSITIVE", "score": 0.99}])
    monkeypatch.setattr(tasks_mod, "get_pipeline", lambda: fake_pipe)
    return fake_pipe