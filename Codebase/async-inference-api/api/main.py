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