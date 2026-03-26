#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8001}"

curl -fsS -X PUT "${BASE_URL}/admin/faults" \
  -H 'content-type: application/json' \
  -d '{"latency_ms": 0, "error_rate": 0.0, "force_unready": true}'

printf '\nForced the application into a not-ready state.\n'
