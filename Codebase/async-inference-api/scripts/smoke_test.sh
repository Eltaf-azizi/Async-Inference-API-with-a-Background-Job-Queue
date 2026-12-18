#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
MAX_WAIT="${MAX_WAIT:-180}"

echo "Submitting job..."
JOB_ID=$(curl -sf -X POST "${BASE_URL}/jobs" \
  -H "Content-Type: application/json" \
  -d '{"text":"smoke test"}' \
  | python -c "import sys,json;print(json.load(sys.stdin)['job_id'])")
echo "Job ID: ${JOB_ID}"

for i in $(seq 1 "${MAX_WAIT}"); do
  STATUS=$(curl -sf "${BASE_URL}/jobs/${JOB_ID}" \
    | python -c "import sys,json;print(json.load(sys.stdin)['status'])")
  echo "[${i}] status=${STATUS}"
  if [[ "${STATUS}" == "finished" ]]; then
    echo "Smoke test passed"
    exit 0
  fi
  if [[ "${STATUS}" == "failed" ]]; then
    echo "Job failed:"
    curl -sf "${BASE_URL}/jobs/${JOB_ID}"
    exit 1
  fi
  sleep 1
done

echo "Timed out waiting for job ${JOB_ID}"
exit 1