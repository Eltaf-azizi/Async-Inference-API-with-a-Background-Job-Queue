# Architecture

## High-level

```
              ┌────────────┐
   HTTP ────▶ │  FastAPI   │
              │  (api)     │
              └─────┬──────┘
                    │ enqueue(job)
                    ▼
              ┌────────────┐
              │   Redis    │◀──── results / status
              └─────┬──────┘
                    │ dequeue(job)
                    ▼
              ┌────────────┐
              │  RQ Worker │──▶ HuggingFace pipeline
              │  (worker)  │
              └────────────┘
```

## Why RQ (not Celery)

- Single queue, single workload — RQ's simplicity is an advantage.
- No separate result backend configuration — Redis stores both.
- Built-in retry, TTLs, and a clean `Job` API.

## Why string-based enqueue works

`Queue.enqueue(run_inference, text)` stores `"worker.tasks.run_inference"` in
Redis. The worker resolves the path when it picks up the job. Because
`worker/model_loader.py` defers the `transformers` import, the API process
never pays that cost.

## Reliability

- **Retries**: `Retry(max=MAX_RETRIES)` — idempotent task.
- **TTLs**: `result_ttl` (1h) and `failure_ttl` (24h) prevent unbounded Redis growth.
- **Graceful shutdown**: worker installs SIGTERM handler and finishes the current job.
- **Health checks**: Compose healthchecks gate startup order.

## Scaling

- Horizontal: `docker compose up --scale worker=N`. RQ distributes jobs.
- True autoscaling in production: Kubernetes HPA + KEDA with a Redis scaler
  watching `rq:queue:inference`.