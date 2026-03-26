#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_URL="${APP_URL:-http://localhost:8001}"
PROM_URL="${PROM_URL:-http://localhost:9091}"
LOKI_URL="${LOKI_URL:-http://localhost:3101}"
TEMPO_URL="${TEMPO_URL:-http://localhost:3201}"
GRAFANA_URL="${GRAFANA_URL:-http://localhost:3001}"

require_command() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Missing required command: $1" >&2
    exit 1
  }
}

wait_for_http() {
  local url="$1"
  local attempts="${2:-40}"
  local delay="${3:-2}"
  local try

  for ((try = 1; try <= attempts; try++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep "$delay"
  done

  echo "Timed out waiting for $url" >&2
  exit 1
}

assert_prometheus_up() {
  local job="$1"
  curl -fsS "${PROM_URL}/api/v1/query?query=up%7Bjob%3D%22${job}%22%7D" | python3 -c '
import json
import sys

job = sys.argv[1]
payload = json.load(sys.stdin)
results = payload["data"]["result"]
if not results or any(item["value"][1] != "1" for item in results):
    raise SystemExit(f"Prometheus target for {job} is not healthy")
' "$job"
}

wait_for_prometheus_up() {
  local job="$1"
  local attempts="${2:-20}"
  local delay="${3:-2}"
  local try

  for ((try = 1; try <= attempts; try++)); do
    if assert_prometheus_up "$job" >/dev/null 2>&1; then
      return 0
    fi
    sleep "$delay"
  done

  echo "Timed out waiting for Prometheus target ${job}" >&2
  exit 1
}

cd "${ROOT_DIR}"

require_command docker
require_command curl
require_command python3
require_command grep
require_command sed

echo "==> Validating configuration"
docker compose config >/dev/null
python3 -m json.tool grafana/dashboards/app-overview.json >/dev/null
docker run --rm --entrypoint promtool \
  -v "${ROOT_DIR}/alerts/app-alerts.yml:/etc/prometheus/app-alerts.yml:ro" \
  prom/prometheus:v3.5.0 check rules /etc/prometheus/app-alerts.yml >/dev/null
docker run --rm \
  -v "${ROOT_DIR}/alloy/config.alloy:/etc/alloy/config.alloy:ro" \
  grafana/alloy:v1.12.0 validate /etc/alloy/config.alloy >/dev/null

echo "==> Running app tests"
docker run --rm \
  -v "${ROOT_DIR}/app:/app" \
  -w /app \
  python:3.12-slim \
  sh -lc "pip install --quiet --disable-pip-version-check --retries 10 --default-timeout 60 -r requirements-dev.txt && pytest -q && ruff check ."

echo "==> Starting the lab"
docker compose up -d --build

wait_for_http "${APP_URL}/healthz"
./scripts/reset-faults.sh >/dev/null || true
wait_for_http "${APP_URL}/readyz"
wait_for_http "${PROM_URL}/-/healthy"
wait_for_http "${GRAFANA_URL}/api/health"

echo "==> Verifying metrics targets"
wait_for_prometheus_up "storefront-app"
wait_for_prometheus_up "alloy"
wait_for_prometheus_up "loki"
wait_for_prometheus_up "otel-collector"
wait_for_prometheus_up "tempo"

echo "==> Verifying logs"
curl -G -fsS "${LOKI_URL}/loki/api/v1/query_range" \
  --data-urlencode 'query={job="storefront-logs"}' \
  --data-urlencode "start=$((($(date +%s)-60)*1000000000))" \
  --data-urlencode "end=$(date +%s%N)" \
  --data-urlencode "limit=2" | python3 -c '
import json
import sys

payload = json.load(sys.stdin)
if not payload["data"]["result"]:
    raise SystemExit("No log lines found in Loki")
'

echo "==> Verifying traces"
curl -fsS "${APP_URL}/api/orders?tenant=retail&mode=normal" >/dev/null
sleep 1
APP_CONTAINER="$(docker compose ps -q app)"
TRACE_ID="$(
  docker logs "${APP_CONTAINER}" --since 5s 2>&1 \
    | grep -oE '"trace_id": "[0-9a-f]+"' \
    | tail -n 1 \
    | sed -E 's/.*"([0-9a-f]+)"/\1/'
)"

if [[ -z "${TRACE_ID}" ]]; then
  echo "Failed to capture a trace ID from application logs" >&2
  exit 1
fi

sleep 8
curl -fsS "${TEMPO_URL}/api/traces/${TRACE_ID}" | python3 -c '
import json
import sys

payload = json.load(sys.stdin)
if not payload.get("batches"):
    raise SystemExit("Trace lookup in Tempo returned no batches")
'

echo "==> Resetting any injected faults"
./scripts/reset-faults.sh >/dev/null || true

echo "Verification passed."
