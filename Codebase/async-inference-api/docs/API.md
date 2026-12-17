# API Reference

Base URL: `http://localhost:8000`

## `GET /health`

Liveness probe. Returns 200 if Redis is reachable.

```json
{ "status": "ok" }
```

## `GET /health/ready`

Readiness probe. Returns 503 if Redis is down or no workers are registered.

```json
{ "status": "ready", "workers": 2, "queue": "inference" }
```

## `POST /jobs`

Enqueue an inference job. Returns **202 Accepted** with the job ID.

**Request**
```json
{ "text": "I absolutely love this project" }
```

**Response 202**
```json
{ "job_id": "f4c0...", "status": "queued" }
```

**Validation errors (422)**
- `text` missing or empty
- `text` longer than 2000 characters

## `GET /jobs/{job_id}`

Returns the job's current status and result (if finished).

**Response 200**
```json
{
  "job_id": "f4c0...",
  "status": "finished",
  "result": {
    "input": "I absolutely love this project",
    "prediction": [{ "label": "POSITIVE", "score": 0.999 }]
  },
  "error": null
}
```

**Statuses**: `queued` · `running` · `finished` · `failed`

**Response 404** if the job ID does not exist.

## `GET /jobs/{job_id}/result`

Returns only the finished result.

**Response 200**
```json
{
  "job_id": "f4c0...",
  "result": { "input": "...", "prediction": [ ... ] }
}
```

**Response 409** while the job is still queued or running.
**Response 404** if the job ID does not exist.