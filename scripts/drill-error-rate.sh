#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8001}"
ERROR_RATE="${1:-0.30}"

curl -fsS -X PUT "${BASE_URL}/admin/faults" \
  -H 'content-type: application/json' \
  -d "{\"latency_ms\": 0, \"error_rate\": ${ERROR_RATE}, \"force_unready\": false}"

printf '\nInjected an error rate of %s into the checkout path.\n' "${ERROR_RATE}"
