"""Health and readiness endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException
from rq import Queue, Worker

from api.dependencies import get_queue, get_redis

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", tags=["health"])
def liveness(redis_conn=Depends(get_redis)):
    try:
        redis_conn.ping()
        return {"status": "ok"}
    except Exception as exc:  # noqa: BLE001
        logger.exception("Liveness check failed")
        raise HTTPException(status_code=503, detail="Redis unavailable") from exc



@router.get("/health/ready", tags=["health"])
def readiness(
    queue: Queue = Depends(get_queue),
    redis_conn=Depends(get_redis),
):
    try:
        redis_conn.ping()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail="Redis unreachable") from exc

    workers = Worker.all(connection=redis_conn)
    if not workers:
        raise HTTPException(status_code=503, detail="No workers available")

    return {"status": "ready", "workers": len(workers), "queue": queue.name}