#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
MAX_ATTEMPTS="${MAX_ATTEMPTS:-90}"

for i in $(seq 1 "${MAX_ATTEMPTS}"); do
  if curl -sf "${BASE_URL}/health" > /dev/null 2>&1; then
    echo "API ready after ${i} attempt(s)"
    exit 0
  fi
  sleep 1
done

echo "API did not become ready after ${MAX_ATTEMPTS} attempts"
exit 1