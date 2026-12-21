import pytest
from pydantic import ValidationError

from api.schemas import JobCreate, JobResponse, JobStatus


def test_job_create_valid():
    j = JobCreate(text="hello")
    assert j.text == "hello"


def test_job_create_empty_rejected():
    with pytest.raises(ValidationError):
        JobCreate(text="")


def test_job_create_too_long_rejected():
    with pytest.raises(ValidationError):
        JobCreate(text="a" * 2001)


def test_job_response_defaults():
    r = JobResponse(job_id="abc", status=JobStatus.QUEUED)
    assert r.result is None
    assert r.error is None


def test_job_status_enum_values():
    assert JobStatus.QUEUED.value == "queued"
    assert JobStatus.RUNNING.value == "running"
    assert JobStatus.FINISHED.value == "finished"
    assert JobStatus.FAILED.value == "failed"