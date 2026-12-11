"""FastAPI dependency helpers."""

from fastapi import Request
from rq import Queue


def get_redis(request: Request):
    return request.app.state.redis


def get_queue(request: Request) -> Queue:
    return request.app.state.queue