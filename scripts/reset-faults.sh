#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8001}"

curl -fsS -X POST "${BASE_URL}/admin/faults/reset"

printf '\nReset all injected failures.\n'
