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
