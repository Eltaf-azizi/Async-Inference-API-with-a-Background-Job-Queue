"""FastAPI application: enqueue jobs, expose status and result endpoints."""

import logging
from contextlib import asynccontextmanager

import redis
from fastapi import FastAPI, HTTPException
from rq import Queue, Retry
from rq.exceptions import NoSuchJobError
from rq.job import Job

from api.config import settings
from api.health import router as health_router
from api.logging_conf import configure_logging
from api.schemas import JobCreate, JobResponse, JobStatus
from worker.tasks import run_inference

configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis.from_url(settings.redis_url, decode_responses=False)
    app.state.queue = Queue(
        name=settings.queue_name,
        connection=app.state.redis,
        default_timeout=settings.job_timeout,
    )
    logger.info("API started; connected to Redis at %s", settings.redis_url)
    try:
        yield
    finally:
        app.state.redis.close()
        logger.info("API shutdown complete")


app = FastAPI(
    title="Async Inference API",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(health_router)

def _map_status(rq_status: str) -> JobStatus:
    mapping = {
        "queued": JobStatus.QUEUED,
        "deferred": JobStatus.QUEUED,
        "scheduled": JobStatus.QUEUED,
        "started": JobStatus.RUNNING,
        "finished": JobStatus.FINISHED,
        "failed": JobStatus.FAILED,
        "stopped": JobStatus.FAILED,
        "canceled": JobStatus.FAILED,
    }
    return mapping.get(rq_status, JobStatus.FAILED)