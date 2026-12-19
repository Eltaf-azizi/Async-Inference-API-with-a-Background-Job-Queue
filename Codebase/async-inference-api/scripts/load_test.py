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


async def wait_for_job(
    client: httpx.AsyncClient, job_id: str, timeout: float = 600.0
) -> str:
    start = time.monotonic()
    while time.monotonic() - start < timeout:
        r = await client.get(f"/jobs/{job_id}")
        r.raise_for_status()
        status = r.json()["status"]
        if status in ("finished", "failed"):
            return status
        await asyncio.sleep(1.0)
    return "timeout"


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=50)
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--timeout", type=float, default=600.0)
    args = parser.parse_args()

    

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
