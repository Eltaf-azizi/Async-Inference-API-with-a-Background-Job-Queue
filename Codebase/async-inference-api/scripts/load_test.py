"""Async load test: submit N concurrent jobs and wait for all to finish.

Usage:
    python scripts/load_test.py --concurrency 50 --base-url http://localhost:8000
"""

import argparse
import asyncio
import sys
import time

import httpx


async def submit_job(client: httpx.AsyncClient, text: str) -> str:
    r = await client.post("/jobs", json={"text": text})
    r.raise_for_status()
    return r.json()["job_id"]

