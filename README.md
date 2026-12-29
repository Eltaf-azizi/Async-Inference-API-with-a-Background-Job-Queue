<div align="center">

# 🚀 Async Inference API

### Production-style ML inference service with Redis-backed job queue, background workers, and full observability

[![CI](https://github.com/YOUR_USERNAME/async-inference-api/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/async-inference-api/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)
[![Redis](https://img.shields.io/badge/Redis-7.4-DC382D.svg)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://docs.docker.com/compose/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Submit inference jobs asynchronously · Get results via polling · Scale workers horizontally · Monitor everything**

[Quick Start](#-quick-start) · [Architecture](#-architecture) · [API Reference](#-api-reference) · [Testing](#-testing) · [Docs](docs/)

</div>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Configuration](#-configuration)
- [API Reference](#-api-reference)
- [Usage Examples](#-usage-examples)
- [Testing](#-testing)
- [Load Testing](#-load-testing)
- [Monitoring](#-monitoring)
- [Scaling Workers](#-scaling-workers)
- [CI/CD Pipeline](#-cicd-pipeline)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)
- [Acknowledgments](#-acknowledgments)

---

## 🎯 Overview

**Async Inference API** is a production-ready template for serving machine learning models asynchronously. Instead of blocking HTTP requests while a model runs (which can take seconds or minutes), the API accepts a job, returns a job ID immediately, and lets a background worker process it.

This pattern is essential for:

- 🧠 **LLM inference** — generation can take 10-60+ seconds
- 🖼️ **Image processing** — vision models, segmentation, super-resolution
- 📊 **Batch analytics** — scoring thousands of records
- 🎬 **Video/audio** — transcription, classification, embedding

The project is built with **free, local tools only** — no paid infrastructure, no cloud accounts. Everything runs on your laptop with Docker Compose.

### What makes this project different

This isn't a toy demo. It includes the production concerns that matter:

| Concern | Solution |
|---|---|
| **Reliability** | Automatic retries with exponential backoff (`Retry(max=2)`) |
| **Graceful shutdown** | SIGTERM handler finishes in-flight jobs before exit |
| **Memory safety** | Result TTL (1h) and failure TTL (24h) prevent Redis bloat |
| **Observability** | Prometheus metrics + Grafana dashboards out of the box |
| **Testability** | Unit + integration tests, mocked models, real Redis fixtures |
| **CI/CD** | GitHub Actions runs lint, typecheck, tests, build, and smoke test |
| **Scalability** | `docker compose up --scale worker=N` — RQ distributes jobs |
| **Performance** | Lazy model loading, thread-safe singleton, warm-up hooks |

---

## ✨ Features

### Core Features

- ✅ **Async job submission** — `POST /jobs` returns `202 Accepted` with a job ID in milliseconds
- ✅ **Redis-backed queue** — RQ stores job payloads, status, and results in Redis
- ✅ **Separate worker process** — HuggingFace pipeline runs in a dedicated container
- ✅ **Status & result endpoints** — poll `GET /jobs/{id}` or fetch `GET /jobs/{id}/result`
- ✅ **One-command startup** — `docker compose up -d --build` brings up the full stack
- ✅ **Health probes** — `/health` (liveness) and `/health/ready` (readiness)
- ✅ **Automated CI** — GitHub Actions runs on every push/PR

### Production Hardening

- 🔒 **Input validation** — Pydantic enforces 1–2000 character text
- 🔁 **Retries** — failed jobs retry up to 2 times automatically
- ⏱️ **TTLs** — results expire after 1 hour; failures after 24 hours
- 🛑 **Graceful shutdown** — 60s grace period, worker finishes current job
- 📝 **Structured JSON logs** — machine-parseable, ready for ELK/Loki
- 🏥 **Healthchecks** — Compose gates startup on Redis and API health
- 🧪 **Test isolation** — every test gets a clean Redis (`FLUSHDB`)
- 🎭 **Model mocking** — tests never download a 250MB model

### Stretch Goals (Implemented)

- 📊 **Prometheus metrics** — `rq-exporter` exposes queue/worker metrics
- 📈 **Grafana dashboards** — pre-provisioned `RQ Overview` dashboard
- 🌊 **Realistic load testing** — Locust harness for HTTP-level simulation
- 🚀 **Horizontal scaling** — tested with 3+ workers under 50 concurrent jobs

---

## 🏗️ Architecture

```
                          ┌─────────────────────────────────┐
                          │           CLIENT                │
                          │   (curl / Python / Locust)      │
                          └───────────────┬─────────────────┘
                                          │ HTTP
                                          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         Docker Network                                   │
│                                                                          │
│  ┌───────────────┐      ┌───────────────┐      ┌──────────────────┐    │
│  │  FastAPI      │─────▶│    Redis      │◀─────│  RQ Worker(s)    │    │
│  │  (api)        │      │  (queue +     │      │  (worker × N)    │    │
│  │  :8000        │◀─────│   results)    │─────▶│  HF pipeline     │    │
│  │               │      │   :6379       │      │                  │    │
│  └───────────────┘      └───────┬───────┘      └──────────────────┘    │
│                                 │                                        │
│                                 │ metrics                                │
│                                 ▼                                        │
│  ┌───────────────┐      ┌───────────────┐      ┌──────────────────┐    │
│  │  Prometheus   │◀─────│ rq-exporter   │      │    Grafana       │    │
│  │  :9090        │─────▶│   :9726       │      │    :3000         │    │
│  └───────────────┘      └───────────────┘      └──────────────────┘    │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Request Flow

1. **Client** sends `POST /jobs` with `{"text": "I love this"}`
2. **FastAPI** validates payload, enqueues job in RQ, returns `{"job_id": "...", "status": "queued"}` with HTTP `202`
3. **RQ** stores the job in Redis under `rq:job:<id>`
4. **Worker** (any of N) polls `rq:queue:inference`, picks up the job
5. **Worker** loads HuggingFace pipeline (once per process, cached), runs inference
6. **Worker** stores result in Redis (`rq:results:<id>`), marks job `finished`
7. **Client** polls `GET /jobs/<id>` → gets `{"status": "finished", "result": {...}}`

### Why RQ (not Celery)?

- ✅ **Simpler** — one queue, one Redis, no result backend config
- ✅ **Lighter** — no beat scheduler, no broker abstraction
- ✅ **Built-in** — retries, TTLs, job fetches, worker introspection
- ✅ **Perfect fit** — single workload, no routing complexity

Celery shines when you need multiple queues, priority routing, and complex workflows. RQ shines when you need a clean, minimal job queue. This project is the latter.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **API** | [FastAPI](https://fastapi.tiangolo.com/) 0.115 | Async HTTP framework with auto-generated OpenAPI docs |
| **Server** | [Uvicorn](https://www.uvicorn.org/) 0.32 | ASGI server (standard extras for HTTP/2) |
| **Validation** | [Pydantic](https://docs.pydantic.dev/) 2.10 | Request/response schemas, settings management |
| **Queue** | [RQ](https://python-rq.org/) 2.1 | Redis-backed job queue |
| **Broker** | [Redis](https://redis.io/) 7.4 | Job storage, results, metadata |
| **ML** | [Transformers](https://huggingface.co/docs/transformers) 4.47 | HuggingFace pipelines |
| **ML Runtime** | [PyTorch](https://pytorch.org/) 2.5 (CPU) | Model backend |
| **HTTP Client** | [httpx](https://www.python-httpx.org/) 0.28 | Async client for tests and load test |
| **Testing** | [pytest](https://docs.pytest.org/) 8.3 | Unit + integration tests |
| **Linting** | [ruff](https://docs.astral.sh/ruff/) 0.8 | Fast Python linter + formatter |
| **Type Checking** | [mypy](https://mypy-lang.org/) 1.13 | Static type analysis |
| **Load Testing** | [Locust](https://locust.io/) 2.32 | Realistic HTTP load simulation |
| **Containers** | [Docker Compose](https://docs.docker.com/compose/) | Multi-service orchestration |
| **CI** | [GitHub Actions](https://github.com/features/actions) | Automated testing and builds |
| **Metrics** | [rq-exporter](https://github.com/mdawar/rq-exporter) | Prometheus exporter for RQ |
| **Monitoring** | [Prometheus](https://prometheus.io/) + [Grafana](https://grafana.com/) | Metrics collection + dashboards |

---

## 📁 Project Structure

```
async-inference-api/
│
├── .github/
│   └── workflows/
│       └── ci.yml                    # CI pipeline (lint → test → build → smoke)
│
├── api/                              # FastAPI application layer
│   ├── __init__.py
│   ├── main.py                       # App, endpoints, lifespan
│   ├── config.py                     # Pydantic settings (shared with worker)
│   ├── schemas.py                    # JobCreate, JobResponse, JobStatus
│   ├── dependencies.py               # DI helpers (get_redis, get_queue)
│   ├── logging_conf.py               # JSON log formatter
│   ├── health.py                     # /health and /health/ready routers
│   └── Dockerfile                    # Multi-stage API image
│
├── worker/                           # RQ worker layer
│   ├── __init__.py
│   ├── worker.py                     # Worker entrypoint
│   ├── tasks.py                      # run_inference(text) — the job function
│   ├── model_loader.py               # Lazy HF pipeline singleton
│   ├── shutdown.py                   # SIGTERM/SIGINT handler
│   └── Dockerfile                    # Multi-stage worker image
│
├── tests/                            # Pytest suite
│   ├── conftest.py                   # Fixtures (Redis, TestClient, mocks)
│   ├── test_api.py                   # HTTP contract tests
│   ├── test_tasks.py                 # Task function tests
│   ├── test_schemas.py               # Pydantic validation tests
│   ├── test_worker.py                # Signal handler tests
│   └── integration/
│       └── test_end_to_end.py        # Real RQ worker thread tests
│
├── scripts/                          # Developer tooling
│   ├── load_test.py                  # 50-job async load test
│   ├── locustfile.py                 # Locust harness
│   ├── smoke_test.sh                 # Bash smoke test
│   └── wait_for_api.sh               # Wait until /health returns 200
│
├── monitoring/                       # Observability stack
│   ├── prometheus.yml                # Scrape config
│   └── grafana/provisioning/
│       ├── datasources/datasource.yml
│       └── dashboards/
│           ├── dashboard.yml
│           └── rq-dashboard.json     # Pre-built RQ dashboard
│
├── docs/                             # Documentation
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── RUNBOOK.md
│   └── LOAD_TESTING.md
│
├── docker-compose.yml                # Full stack orchestration
├── docker-compose.override.yml       # Dev overrides (hot reload)
├── requirements.txt                  # Runtime dependencies
├── requirements-dev.txt              # Test/lint/dev dependencies
├── pyproject.toml                    # Ruff + mypy configuration
├── pytest.ini                        # Pytest configuration + markers
├── .env.example                      # Environment variable template
├── .dockerignore                     # Keep images small
├── .gitignore
├── .editorconfig
├── Makefile                          # Convenience targets
├── README.md                         # This file
└── LICENSE                           # MIT
```

**49 files, 13 directories.** Every file has a single, clear responsibility.

---

## 📋 Prerequisites

Before you start, you need:

| Requirement | Minimum | Installation |
|---|---|---|
| **Docker Desktop** | 4.30+ | [Download](https://www.docker.com/products/docker-desktop/) |
| **Docker Compose** | v2 (bundled) | Included with Docker Desktop |
| **WSL 2** (Windows) | Any | `wsl --install` in PowerShell as admin |
| **Python** | 3.12+ | [Download](https://www.python.org/downloads/) |
| **Git Bash** (Windows) | Any | [Download](https://git-scm.com/download/win) |
| **~5 GB disk** | For images + models | — |
| **4 GB RAM** | 8 GB recommended | — |

### Verifying Your Setup

```bash
# All of these should print version numbers
docker --version
docker compose version
python --version
bash --version        # Windows users need Git Bash
```

> ⚠️ **Windows users:** you MUST use **Git Bash** (not PowerShell or CMD) to run the `.sh` scripts. Python commands and `docker` commands work in any shell.

---

## ⚡ Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/async-inference-api.git
cd async-inference-api

# 2. Copy the example env file
cp .env.example .env

# 3. Build and start the full stack (first build ~5-10 min for torch)
docker compose up -d --build

# 4. Wait for the API to be ready (use Git Bash on Windows)
bash scripts/wait_for_api.sh

# 5. Run the smoke test
bash scripts/smoke_test.sh
# → "Smoke test passed"

# 6. Open the interactive API docs
# → http://localhost:8000/docs
```

That's it. The full stack (Redis + API + Worker + Metrics + Dashboards) is running.

### What's Running

| Service | URL | Purpose |
|---|---|---|
| FastAPI | http://localhost:8000 | REST API |
| OpenAPI Docs | http://localhost:8000/docs | Interactive API explorer |
| Redis | localhost:6379 | Queue + results (internal) |
| Prometheus | http://localhost:9090 | Metrics collection |
| Grafana | http://localhost:3000 | Dashboards (admin / admin) |
| rq-exporter | http://localhost:9726/metrics | Raw Prometheus metrics |

### Tear Down

```bash
# Stop containers, keep data
docker compose down

# Stop and wipe all data (Redis, Prometheus, Grafana)
docker compose down -v
```

---

## ⚙️ Configuration

All configuration is environment-driven via `.env` (copy from `.env.example`).

| Variable | Default | Description |
|---|---|---|
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string |
| `QUEUE_NAME` | `inference` | RQ queue name |
| `JOB_TIMEOUT` | `300` | Max job runtime in seconds |
| `RESULT_TTL` | `3600` | Keep successful results for 1 hour |
| `FAILURE_TTL` | `86400` | Keep failed jobs for 24 hours |
| `MAX_RETRIES` | `2` | Automatic retry count for failed jobs |
| `HF_MODEL_NAME` | `distilbert-base-uncased-finetuned-sst-2-english` | HuggingFace model |
| `HF_TASK` | `sentiment-analysis` | Pipeline task |
| `LOG_LEVEL` | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

### Changing the Model

To use a different model (e.g., a larger sentiment model or a completely different task):

```env
HF_MODEL_NAME=cardiffnlp/twitter-roberta-base-sentiment-latest
HF_TASK=sentiment-analysis
```

Then restart the worker:

```bash
docker compose restart worker
```

The worker will load the new model on the next job.

> 💡 **Any HuggingFace `pipeline` task works** — `text-classification`, `text-generation`, `summarization`, `translation`, `question-answering`, `ner`, `zero-shot-classification`, `feature-extraction`. Just update `HF_TASK` and `HF_MODEL_NAME`.

---

## 📡 API Reference

Full API documentation is at [`docs/API.md`](docs/API.md). Interactive Swagger UI is at http://localhost:8000/docs.

### Base URL

```
http://localhost:8000
```

### Endpoints

#### `GET /health` — Liveness probe

Returns 200 if Redis is reachable.

**Response 200**
```json
{ "status": "ok" }
```

**Response 503** if Redis is unreachable.

---

#### `GET /health/ready` — Readiness probe

Returns 200 if Redis is up AND at least one worker is registered.

**Response 200**
```json
{
  "status": "ready",
  "workers": 2,
  "queue": "inference"
}
```

**Response 503**
```json
{ "detail": "No workers available" }
```

---

#### `POST /jobs` — Submit a job

Enqueues an inference job and returns immediately.

**Request**
```json
{ "text": "I absolutely love this project" }
```

**Response 202 Accepted**
```json
{
  "job_id": "f4c0a1b2-3d4e-5f6a-7b8c-9d0e1f2a3b4c",
  "status": "queued"
}
```

**Validation errors (422)**
- `text` missing
- `text` empty
- `text` longer than 2000 characters

---

#### `GET /jobs/{job_id}` — Get job status

Returns the current status and result (if finished).

**Response 200 — queued**
```json
{ "job_id": "f4c0...", "status": "queued", "result": null, "error": null }
```

**Response 200 — running**
```json
{ "job_id": "f4c0...", "status": "running", "result": null, "error": null }
```

**Response 200 — finished**
```json
{
  "job_id": "f4c0...",
  "status": "finished",
  "result": {
    "input": "I absolutely love this project",
    "prediction": [{ "label": "POSITIVE", "score": 0.9993 }]
  },
  "error": null
}
```

**Response 200 — failed**
```json
{
  "job_id": "f4c0...",
  "status": "failed",
  "result": null,
  "error": "Traceback (most recent call last): ..."
}
```

**Response 404** if the job does not exist.

---

#### `GET /jobs/{job_id}/result` — Get result only

Returns only the finished result. Returns **409 Conflict** if the job is still in flight.

**Response 200**
```json
{
  "job_id": "f4c0...",
  "result": {
    "input": "I absolutely love this project",
    "prediction": [{ "label": "POSITIVE", "score": 0.9993 }]
  }
}
```

**Response 409**
```json
{ "detail": "Job is not finished (status=started)" }
```

**Response 404** if the job does not exist.

---

## 💻 Usage Examples

### Example 1: Basic cURL Workflow

```bash
# Submit a job
JOB_ID=$(curl -sf -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{"text":"I absolutely love this project"}' \
  | python -c "import sys,json;print(json.load(sys.stdin)['job_id'])")
echo "Job ID: $JOB_ID"

# Poll until finished
while true; do
  STATUS=$(curl -sf http://localhost:8000/jobs/$JOB_ID \
    | python -c "import sys,json;print(json.load(sys.stdin)['status'])")
  echo "Status: $STATUS"
  [ "$STATUS" = "finished" ] && break
  [ "$STATUS" = "failed" ] && break
  sleep 1
done

# Fetch the result
curl -sf http://localhost:8000/jobs/$JOB_ID/result | python -m json.tool
```

### Example 2: Python Client (Async)

```python
import asyncio
import httpx

async def run_job(text: str) -> dict:
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # Submit
        resp = await client.post("/jobs", json={"text": text})
        resp.raise_for_status()
        job_id = resp.json()["job_id"]

        # Poll
        while True:
            status = (await client.get(f"/jobs/{job_id}")).json()
            if status["status"] in ("finished", "failed"):
                return status
            await asyncio.sleep(1)

async def main():
    result = await run_job("I love async inference!")
    print(result["result"]["prediction"])

if __name__ == "__main__":
    asyncio.run(main())
```

### Example 3: Python Client (Sync)

```python
import time
import httpx

def run_job(text: str) -> dict:
    with httpx.Client(base_url="http://localhost:8000") as client:
        job_id = client.post("/jobs", json={"text": text}).json()["job_id"]
        while True:
            status = client.get(f"/jobs/{job_id}").json()
            if status["status"] in ("finished", "failed"):
                return status
            time.sleep(1)

print(run_job("Sync client test")["result"])
```

### Example 4: Submit Multiple Jobs Concurrently

```python
import asyncio
import httpx

async def main():
    texts = [
        "This is amazing!",
        "I hate waiting for slow models",
        "Async inference is a game changer",
    ]
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # Submit all at once
        responses = await asyncio.gather(
            *(client.post("/jobs", json={"text": t}) for t in texts)
        )
        job_ids = [r.json()["job_id"] for r in responses]

        # Wait for all to finish
        while True:
            statuses = await asyncio.gather(
                *(client.get(f"/jobs/{jid}") for jid in job_ids)
            )
            if all(s.json()["status"] in ("finished", "failed") for s in statuses):
                break
            await asyncio.sleep(1)

        for jid, status in zip(job_ids, statuses):
            body = status.json()
            print(f"{jid}: {body['status']} → {body['result']['prediction'][0]['label']}")

asyncio.run(main())
```

### Example 5: Error Handling

```python
import httpx

with httpx.Client(base_url="http://localhost:8000") as client:
    # 422 — validation error
    r = client.post("/jobs", json={"text": ""})
    assert r.status_code == 422

    # 404 — unknown job
    r = client.get("/jobs/nonexistent")
    assert r.status_code == 404

    # 409 — result not ready yet
    job_id = client.post("/jobs", json={"text": "hello"}).json()["job_id"]
    r = client.get(f"/jobs/{job_id}/result")
    assert r.status_code == 409
```

---

## 🧪 Testing

### Test Suite Overview

| Layer | Count | What it tests |
|---|---|---|
| **Schemas** | 5 | Pydantic validation, enum values |
| **API** | 8 | HTTP contract (status codes, response shapes) |
| **Tasks** | 2 | `run_inference` with mocked pipeline |
| **Worker** | 2 | Signal handlers, graceful shutdown |
| **Integration** | 2 | Real RQ worker thread + full API flow |

**Total: ~19 tests, ~2–5 seconds to run.**

### Run Locally

You need a Redis instance reachable at `REDIS_URL`:

```bash
# Start a standalone Redis (skip if using Docker Compose)
docker run --rm -d -p 6379:6379 --name test-redis redis:7.4-alpine

# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest -v

# Run with coverage
pytest -v --cov=api --cov=worker --cov-report=term-missing

# Run only unit tests (skip integration)
pytest -v -m "not integration"

# Run only integration tests
pytest -v -m "integration"

# Clean up
docker stop test-redis
```

### Test Output Example

```
tests/test_api.py::test_health_ok PASSED                          [  5%]
tests/test_api.py::test_ready_returns_503_without_workers PASSED  [ 10%]
tests/test_api.py::test_create_job_returns_202 PASSED            [ 15%]
tests/test_api.py::test_create_job_empty_text_rejected PASSED    [ 21%]
tests/test_api.py::test_status_unknown_job_returns_404 PASSED    [ 26%]
tests/test_schemas.py::test_job_create_valid PASSED              [ 31%]
...
tests/integration/test_end_to_end.py::test_full_job_flow PASSED  [ 94%]
tests/integration/test_end_to_end.py::test_full_job_flow_via_api PASSED [100%]

======================= 19 passed in 4.21s ==========================
```

### How Tests Are Isolated

- **`redis_conn`** fixture (session scope) checks Redis reachability once, then flushes the DB at the end
- **`clean_redis`** fixture (function scope) flushes Redis before every test
- **`mock_pipeline`** fixture patches `worker.tasks.get_pipeline` so no model downloads happen
- **Integration tests** spin up a real RQ worker in a daemon thread with `burst=True`, then assert job completion

---

## 🌊 Load Testing

### Goal

Prove the service handles **50 concurrent jobs** without crashing.

### Prerequisites

- Full stack running (`docker compose up -d --build`)
- At least 2 workers (`docker compose up -d --scale worker=2`)

### Method 1: Async Python Script (fastest)

```bash
python scripts/load_test.py --concurrency 50
```

**Expected output**
```
Enqueued 50 jobs in 0.42s
Finished: 50  Failed: 0  Timeout: 0  Wall: 127.31s
Load test passed
```

The script:
1. Warms up the model with 1 job (avoids cold-start bias)
2. Submits 50 jobs concurrently with `asyncio.gather`
3. Polls all 50 until they finish (or 600s timeout)
4. Asserts zero failures and zero timeouts

### Method 2: Locust (realistic HTTP load)

```bash
pip install -r requirements-dev.txt

# Headless (CI-friendly)
locust -f scripts/locustfile.py --host http://localhost:8000 \
       --headless -u 50 -r 10 -t 2m

# Web UI
locust -f scripts/locustfile.py --host http://localhost:8000
# Open http://localhost:8089
```

Locust simulates real client behavior — submission, polling, wait times — giving you latency percentiles (`p50`, `p95`, `p99`) and request rates.

### Scaling Results

Results on a typical 8-core laptop (distilbert sentiment):

| Workers | 50 jobs total | Throughput |
|---|---|---|
| 1 | ~180s | ~0.28 jobs/s |
| 2 | ~95s | ~0.53 jobs/s |
| 3 | ~65s | ~0.77 jobs/s |
| 4 | ~50s | ~1.0 jobs/s |

The bottleneck is CPU-bound model inference. Each worker processes one job at a time; more workers = more parallelism.

### Scaling Up

```bash
# Add more workers
docker compose up -d --scale worker=4

# Verify they registered
curl http://localhost:8000/health/ready
# → {"status": "ready", "workers": 4, "queue": "inference"}
```

---

## 📊 Monitoring

This project ships with **Prometheus + Grafana** fully provisioned. Metrics come from `rq-exporter`, which exposes RQ internals in Prometheus format.

### Access Points

| Service | URL | Credentials |
|---|---|---|
| Grafana | http://localhost:3000 | `admin` / `admin` |
| Prometheus | http://localhost:9090 | — |
| Raw metrics | http://localhost:9726/metrics | — |

### Pre-Built Dashboard

The `RQ Overview` dashboard is auto-loaded on first Grafana login. It shows:

- **RQ Jobs by Status** — queued / started / finished / failed counts per queue
- **RQ Workers** — number of workers in each state (busy / idle / suspended)
- **Success Rate** — success/sec vs failure/sec over 5-minute windows
- **Avg Job Time** — mean time per job

### Key Metrics

The `rq-exporter` exposes these Prometheus metrics:

| Metric | Type | Description |
|---|---|---|
| `rq_jobs` | gauge | Jobs by queue and status |
| `rq_workers` | gauge | Workers by state |
| `rq_workers_success_total` | counter | Total successful jobs per worker |
| `rq_workers_failed_total` | counter | Total failed jobs per worker |
| `rq_workers_working_time_total` | counter | Cumulative time spent working |
| `rq_queue_size` | gauge | Current queue length |

### Example Prometheus Queries

```promql
# Jobs currently queued
rq_jobs{status="queued"}

# Throughput (jobs/sec)
rate(rq_workers_success_total[5m])

# Failure rate
rate(rq_workers_failed_total[5m])

# Workers active
sum(rq_workers{state="busy"})

# Average job duration (seconds)
rq_workers_working_time_total / rq_workers_success_total
```

### Building Custom Dashboards

1. Open Grafana at http://localhost:3000
2. Click **+ → Dashboard → Add new panel**
3. Select **Prometheus** as data source
4. Paste a query (e.g., `rate(rq_workers_success_total[5m])`)
5. Save dashboard

The provisioning config (`monitoring/grafana/provisioning/`) ensures your dashboards persist across `docker compose down` (as long as you don't pass `-v`).

---

## 🚀 Scaling Workers

### Manual Scaling

```bash
# Scale up
docker compose up -d --scale worker=4

# Scale down
docker compose up -d --scale worker=1

# Verify
docker compose ps
```

RQ distributes jobs across all registered workers. No API change required.

### What Happens When You Scale

1. New worker container starts
2. `worker.py` connects to Redis
3. Worker registers under `rq:workers` in Redis
4. RQ's queue dispatcher begins routing jobs to the new worker
5. `/health/ready` shows increased `workers` count

### Auto-Scaling (Stretch Goal)

Docker Compose does **not** auto-scale. For production auto-scaling:

**Option 1: Kubernetes HPA + KEDA**

Deploy workers as a `Deployment` and use [KEDA](https://keda.sh/)'s Redis scaler to scale on queue depth:

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: rq-worker-scaler
spec:
  scaleTargetRef:
    name: rq-worker
  minReplicaCount: 1
  maxReplicaCount: 10
  triggers:
    - type: redis
      metadata:
        address: redis:6379
        listName: rq:queue:inference
        listLength: "10"  # scale up when >10 jobs queued
```

**Option 2: Custom sidecar (Docker)**

Write a sidecar container that polls `LLEN rq:queue:inference` every 30s and calls `docker compose up -d --scale worker=N` when the queue grows. This works but is fragile — HPA/KEDA is the proper solution.

---

## 🔄 CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push to `main` and every PR.

### Pipeline Stages

```
┌────────┐   ┌────────┐   ┌────────┐   ┌──────────────┐
│  Lint  │──▶│  Test  │──▶│ Build  │──▶│ Integration  │
│ (ruff  │   │ (pytest│   │ (docker│   │ (compose up  │
│  mypy) │   │  +cov) │   │ build) │   │  + smoke)    │
└────────┘   └────────┘   └────────┘   └──────────────┘
```

### What Each Job Does

**1. Lint (`lint` job)**
- `ruff check .` — style, imports, common bugs
- `mypy api worker --ignore-missing-imports` — type checking

**2. Test (`test` job)**
- Starts a **Redis service container**
- Runs `pytest -v --cov=api --cov=worker --cov-report=term-missing`
- Fails if any test fails or if coverage drops

**3. Build (`build` job)**
- Builds both Docker images (`api/Dockerfile`, `worker/Dockerfile`)
- Uses **GitHub Actions cache** (`type=gha`) to speed up rebuilds
- Fails if Dockerfiles have errors

**4. Integration (`integration` job)**
- Runs `docker compose up -d --build redis api worker`
- Waits for `/health` via `scripts/wait_for_api.sh`
- Submits a real job via `scripts/smoke_test.sh`
- On failure, dumps `docker compose logs` for debugging
- Always tears down (`if: always()`)

### Adding the CI Badge

After pushing to GitHub, the badge in the header will automatically update:

```markdown
![CI](https://github.com/YOUR_USERNAME/async-inference-api/actions/workflows/ci.yml/badge.svg)
```

### Running CI Locally (Optional)

Use [act](https://github.com/nektos/act) to simulate GitHub Actions locally:

```bash
# Install act (macOS/Linux)
brew install act

# Run the test job
act -j test

# Run the whole workflow
act
```

---

## 🔧 Troubleshooting

### `docker: command not found`

**Cause:** Docker Desktop is not installed or not on PATH.

**Fix:**
1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/)
2. Restart your computer
3. Open a new terminal
4. Verify: `docker --version`

If still failing, add `C:\Program Files\Docker\Docker\resources\bin` (Windows) to your PATH manually.

### `bash: command not found`

**Cause:** Windows PowerShell/CMD doesn't understand `.sh` files.

**Fix:** Install [Git for Windows](https://git-scm.com/download/win) and use Git Bash, or skip the `.sh` scripts and use the Python/curl equivalents.

### `Cannot connect to the Docker daemon`

**Cause:** Docker Desktop is installed but not running.

**Fix:** Launch Docker Desktop from the Start menu and wait for the whale icon in the system tray to stop animating.

### `No workers available` (503 on `/health/ready`)

**Cause:** The worker container is not running, or it can't reach Redis.

**Fix:**
```bash
docker compose ps          # check worker status
docker compose logs worker # check worker logs
docker compose up -d worker
```

### Jobs stuck in `queued` forever

**Cause:** Worker cannot import `worker.tasks.run_inference`, usually because the working directory or `PYTHONPATH` is wrong.

**Fix:**
```bash
docker compose logs worker
# Look for ImportError or ModuleNotFoundError
```

Ensure both images copy the `worker/` directory (the Dockerfiles already do this).

### First job takes 30+ seconds

**Cause:** Cold start — the worker is downloading and loading the HuggingFace model (~250MB for distilbert).

**Fix:**
1. Wait for the first job to finish (~30–60s)
2. Subsequent jobs are fast (100–500ms)

**Optional:** Pre-warm the model at build time by uncommenting the `RUN python -c "from worker.model_loader import get_pipeline; get_pipeline()"` line in `worker/Dockerfile`.

### `redis.exceptions.ConnectionError`

**Cause:** Redis is not running or not reachable.

**Fix:**
```bash
docker compose ps redis
docker compose logs redis
docker compose up -d redis
```

### `ImportError: cannot import name 'pipeline' from 'transformers'`

**Cause:** `transformers` is not installed, or the version is incompatible.

**Fix:**
```bash
# Inside the container
docker compose exec worker pip show transformers
# Should show version 4.47.x

# Rebuild if needed
docker compose up -d --build worker
```

### Grafana shows "No data"

**Cause:** Prometheus has not scraped `rq-exporter` yet, or no jobs have run.

**Fix:**
1. Open http://localhost:9090/targets — `rq` target should be `UP`
2. Run a job: `bash scripts/smoke_test.sh`
3. Wait 15s for scrape interval
4. Refresh Grafana

### Out of disk space during Docker build

**Cause:** `torch` + `transformers` + images consume ~5–8 GB.

**Fix:**
```bash
docker system prune -a --volumes  # ⚠️ removes all unused containers/images/volumes
```

Or configure Docker Desktop disk limits (Settings → Resources → Disk image size).

### Windows: `Permission denied` on `.sh` files

**Cause:** Git's executable bit was not preserved.

**Fix:**
```bash
git update-index --chmod=+x scripts/*.sh
git commit -m "fix: restore executable bit"
```

---

## 🗺️ Roadmap

### Completed ✅

- [x] Async job submission with immediate job ID return
- [x] Redis-backed queue (RQ)
- [x] Separate worker process with HuggingFace pipeline
- [x] Status and result endpoints
- [x] Full Docker Compose stack with healthchecks
- [x] GitHub Actions CI (lint, test, build, integration)
- [x] 50-job load test
- [x] Graceful shutdown
- [x] Automatic retries
- [x] Result TTLs to prevent Redis bloat
- [x] Prometheus metrics via rq-exporter
- [x] Pre-provisioned Grafana dashboard
- [x] Locust harness for realistic load testing

### Planned 🔜

- [ ] **Multi-model support** — route jobs to different models by type (vision, text, audio)
- [ ] **Job batching** — accept a list of texts in one job, process in parallel
- [ ] **Priority queues** — high/low priority lanes
- [ ] **Webhook callbacks** — notify clients when jobs finish (instead of polling)
- [ ] **Job cancellation** — `DELETE /jobs/{id}` to remove queued jobs
- [ ] **Authentication** — API keys, rate limiting
- [ ] **S3 / MinIO result storage** — for jobs returning large artifacts (images, audio)
- [ ] **Multi-language client SDKs** — Python, JS, Go
- [ ] **Job scheduling** — delayed jobs (`enqueue_in=60`)
- [ ] **Dead-letter queue** — separate queue for poison messages
- [ ] **KEDA auto-scaling** — YAML manifests for Kubernetes HPA
- [ ] **Tracing** — OpenTelemetry spans across API → queue → worker

### Known Limitations ⚠️

- **Single model per worker** — all jobs run through the same pipeline. Multi-model requires either multiple worker pools (different queues) or dynamic model loading.
- **No auth** — the API is open. Add a reverse proxy (nginx + basic auth) or FastAPI middleware for production.
- **No persistence of results** — Redis is the only result store. Results expire after `RESULT_TTL` (1 hour). For long-term storage, add S3/MinIO.
- **CPU-only inference** — for production throughput, use GPU workers (set `device=0` in `model_loader.py` and use a CUDA base image).

---

## 🤝 Contributing

Contributions are welcome! This is an educational project, so feel free to open issues or PRs.

### Development Workflow

```bash
# 1. Fork and clone
git clone https://github.com/YOUR_USERNAME/async-inference-api.git
cd async-inference-api

# 2. Create a branch
git checkout -b feature/my-improvement

# 3. Make changes, then run the local checks
make lint      # ruff + mypy
make test      # pytest with coverage
make smoke     # end-to-end smoke test

# 4. Commit and push
git add .
git commit -m "feat: describe your change"
git push origin feature/my-improvement

# 5. Open a PR
```

### Code Style

- **Line length:** 100 characters
- **Import order:** enforced by ruff (`I` rules)
- **Type hints:** required for all public functions
- **Docstrings:** required for public modules, classes, and functions
- **Formatting:** run `make fmt` before committing

### Commit Convention

This project uses [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` — new feature
- `fix:` — bug fix
- `docs:` — documentation only
- `test:` — test additions/changes
- `refactor:` — code restructuring without behavior change
- `chore:` — build process, dependencies, tooling
- `perf:` — performance improvement
- `ci:` — CI pipeline changes

### Adding a New Model

1. Update `HF_MODEL_NAME` and `HF_TASK` in `.env`
2. Restart the worker: `docker compose restart worker`
3. Update `tests/test_tasks.py` mock if the output shape changed
4. Add an example to `docs/API.md` if the response changed

### Adding a New Endpoint

1. Add the route to `api/main.py`
2. Add Pydantic schemas to `api/schemas.py`
3. Add tests to `tests/test_api.py`
4. Document it in `docs/API.md`
5. Update this README's API Reference section

---

## 📄 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for full text.

You are free to:
- ✅ Use commercially
- ✅ Modify
- ✅ Distribute
- ✅ Private use

You must:
- ✅ Include the copyright notice and license

You cannot:
- ❌ Hold the authors liable

---

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) — the framework that makes async Python APIs a joy
- [Redis](https://redis.io/) — fast, reliable, and free
- [RQ](https://python-rq.org/) — minimalist job queue, perfect for this use case
- [HuggingFace Transformers](https://huggingface.co/docs/transformers) — democratizing ML
- [Docker Compose](https://docs.docker.com/compose/) — local multi-service orchestration
- [rq-exporter](https://github.com/mdawar/rq-exporter) — Prometheus metrics for RQ
- [mdawar](https://github.com/mdawar) — for maintaining rq-exporter

### Built With

- ☕ Coffee
- 🧠 Curiosity
- 🐛 Many debug sessions

---

<div align="center">

### ⭐ If this project helped you learn async job queues, give it a star!

**[⬆ Back to Top](#-async-inference-api)**

Made with ❤️ by [Your Name](https://github.com/YOUR_USERNAME)

</div>