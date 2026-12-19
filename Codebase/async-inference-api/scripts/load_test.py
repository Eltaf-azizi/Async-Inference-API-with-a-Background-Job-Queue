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

    
    async with httpx.AsyncClient(base_url=args.base_url, timeout=30.0) as client:
        # Warm-up so the first real job is not paying model-load latency.
        warm = await submit_job(client, "warmup")
        await wait_for_job(client, warm, timeout=args.timeout)

        texts = [f"Load test job number {i}" for i in range(args.concurrency)]

        t0 = time.perf_counter()
        job_ids = await asyncio.gather(*(submit_job(client, t) for t in texts))
        t_enqueue = time.perf_counter() - t0
        print(f"Enqueued {len(job_ids)} jobs in {t_enqueue:.2f}s")

        t1 = time.perf_counter()
        results = await asyncio.gather(
            *(wait_for_job(client, jid, timeout=args.timeout) for jid in job_ids)
        )
        t_total = time.perf_counter() - t1

        finished = results.count("finished")
        failed = results.count("failed")
        timed_out = results.count("timeout")
        print(
            f"Finished: {finished}  Failed: {failed}  Timeout: {timed_out}  "
            f"Wall: {t_total:.2f}s"
        )
        if failed or timed_out:
            return 1
        print("Load test passed")
        return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
