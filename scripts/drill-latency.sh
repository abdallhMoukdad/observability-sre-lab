#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8001}"
LATENCY_MS="${1:-900}"

curl -fsS -X PUT "${BASE_URL}/admin/faults" \
  -H 'content-type: application/json' \
  -d "{\"latency_ms\": ${LATENCY_MS}, \"error_rate\": 0.0, \"force_unready\": false}"

printf '\nInjected %sms of latency into the checkout path.\n' "${LATENCY_MS}"
