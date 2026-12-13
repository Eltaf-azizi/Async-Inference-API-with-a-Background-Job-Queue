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

