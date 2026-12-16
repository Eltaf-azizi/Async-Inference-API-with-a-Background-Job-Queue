# Runbook

## Start the stack

```bash
docker compose up -d --build
bash scripts/wait_for_api.sh
```

## Stop

```bash
docker compose down         # keeps volumes
docker compose down -v      # wipes Redis and Grafana data
```

## Scale workers

```bash
docker compose up -d --scale worker=4
```

## Inspect logs

```bash
docker compose logs -f api
docker compose logs -f worker
```

## Manual smoke test

```bash
bash scripts/smoke_test.sh
```

## Redis inspection

```bash
docker compose exec redis redis-cli
# > KEYS rq:*
# > LRANGE rq:queue:inference 0 -1
```

## Common failures

| Symptom | Cause | Fix |
|---|---|---|
| `/health/ready` returns 503 | No worker container running | `docker compose up -d worker` |
| Jobs stuck in `queued` | Worker cannot resolve `worker.tasks.run_inference` | Check `docker compose logs worker` |
| First job takes 30s | Model cold start | Warm-up by submitting one job after startup |
| `redis.exceptions.ConnectionError` | Redis not ready | Compose healthcheck handles this; check `docker compose ps` |