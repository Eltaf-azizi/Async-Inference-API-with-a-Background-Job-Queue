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