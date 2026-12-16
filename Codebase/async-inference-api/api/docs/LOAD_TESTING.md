# Load Testing

Goal: prove the service handles **50 concurrent jobs** without crashing.

## Prerequisites

- Full stack running (`docker compose up -d --build`)
- 2+ workers (`docker compose up -d --scale worker=2`)

## Run

```bash
python scripts/load_test.py --concurrency 50
```

Expected:
- All 50 jobs enqueued in < 1s.
- All 50 finish within a few minutes (depends on worker count).
- Zero failures, zero timeouts.

Sample output:

```
Enqueued 50 jobs in 0.42s
Finished: 50  Failed: 0  Timeout: 0  Wall: 127.31s
Load test passed
```

## Locust (realistic load)

```bash
pip install -r requirements-dev.txt
locust -f scripts/locustfile.py --host http://localhost:8000 \
       --headless -u 50 -r 10 -t 2m
```

Open http://localhost:8089 in web mode (`locust -f ... --host ...`).

## Scaling guidance

| Workers | Expected throughput (CPU) |
|---|---|
| 1 | ~2 jobs/s |
| 2 | ~4 jobs/s |
| 4 | ~8 jobs/s |

Bottleneck is the HuggingFace pipeline. For higher throughput, batch inputs
or move to a GPU worker pool.