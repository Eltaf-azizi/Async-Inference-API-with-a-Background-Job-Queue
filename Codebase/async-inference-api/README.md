# Async Inference API

A production-style, Dockerised ML inference service with a Redis-backed
background job queue, a separate HuggingFace worker, Prometheus/Grafana
observability, and a fully automated CI pipeline.

## Architecture

```
Client ──▶ FastAPI ──▶ Redis (queue) ──▶ RQ Worker ──▶ HuggingFace pipeline
             │                              │
             └──────▶ Redis (results) ◀─────┘
```

- **API** accepts a job, enqueues it, returns a `job_id` immediately (202 Accepted).
- **Worker** pulls jobs from Redis, runs a HuggingFace pipeline, stores the result.
- **Status endpoint** reports `queued` / `running` / `finished` / `failed`.
- **Result endpoint** returns the model output once the job is finished.

## Quick Start

```bash
# 1. Bring up the full stack
docker compose up -d --build

# 2. Wait for the API to be ready
bash scripts/wait_for_api.sh

# 3. Submit a job
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{"text":"I absolutely love this project"}'
# → {"job_id":"...","status":"queued"}

# 4. Poll status
curl http://localhost:8000/jobs/<job_id>

# 5. Get result
curl http://localhost:8000/jobs/<job_id>/result

# 6. Scale workers
docker compose up -d --scale worker=3

# 7. 50-job load test
python scripts/load_test.py --concurrency 50

# 8. (Optional) Grafana at http://localhost:3000  (admin / admin)
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness (Redis ping) |
| `GET` | `/health/ready` | Readiness (Redis + workers available) |
| `POST` | `/jobs` | Enqueue a job, returns `job_id` |
| `GET` | `/jobs/{id}` | Status + result (if finished) |
| `GET` | `/jobs/{id}/result` | Result only (409 if not finished) |

## Development

```bash
# Run tests locally (needs Redis on :6379)
docker run --rm -d -p 6379:6379 redis:7.4-alpine
pip install -r requirements-dev.txt
pytest -v
```

## Definition of Done

- [x] End-to-end job flow works via `docker compose up`
- [x] CI runs and passes tests (lint + unit + integration + smoke)
- [x] Handles 50 concurrent jobs without crashing
- [x] Prometheus + Grafana metrics (stretch)
- [x] Graceful shutdown, retries, TTLs

## Documentation

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/API.md`](docs/API.md)
- [`docs/RUNBOOK.md`](docs/RUNBOOK.md)
- [`docs/LOAD_TESTING.md`](docs/LOAD_TESTING.md)

## License

MIT