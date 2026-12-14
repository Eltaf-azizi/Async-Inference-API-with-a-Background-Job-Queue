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



@app.post(
    "/jobs",
    response_model=JobResponse,
    status_code=202,
    tags=["jobs"],
)



@app.get("/jobs/{job_id}", response_model=JobResponse, tags=["jobs"])
def get_job_status(job_id: str) -> JobResponse:
    """Return the current status (and result if finished) of a job."""
    try:
        job = Job.fetch(job_id, connection=app.state.redis)
    except NoSuchJobError as exc:
        raise HTTPException(status_code=404, detail="Job not found") from exc

    return JobResponse(
        job_id=job.id,
        status=_map_status(job.get_status()),
        result=job.result if job.is_finished else None,
        error=str(job.exc_info) if job.is_failed else None,
    )


@app.get("/jobs/{job_id}/result", tags=["jobs"])
def get_job_result(job_id: str) -> dict:
    """Return only the finished result; 409 while the job is still in flight."""
    try:
        job = Job.fetch(job_id, connection=app.state.redis)
    except NoSuchJobError as exc:
        raise HTTPException(status_code=404, detail="Job not found") from exc

    if not job.is_finished:
        raise HTTPException(
            status_code=409,
            detail=f"Job is not finished (status={job.get_status()})",
        )
    return {"job_id": job.id, "result": job.result}




def create_job(payload: JobCreate) -> JobResponse:
    """Enqueue an inference job and return its ID immediately."""
    job = app.state.queue.enqueue(
        run_inference,
        payload.text,
        job_timeout=settings.job_timeout,
        result_ttl=settings.result_ttl,
        failure_ttl=settings.failure_ttl,
        retry=Retry(max=settings.max_retries),
    )
    logger.info("Enqueued job %s", job.id)
    return JobResponse(job_id=job.id, status=JobStatus.QUEUED)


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