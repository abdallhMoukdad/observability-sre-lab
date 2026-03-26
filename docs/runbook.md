# Runbook

## Start The Lab

```bash
make up
```

## Confirm Baseline Health

1. Open Grafana at `http://localhost:3001`.
2. Open Prometheus at `http://localhost:9091`.
3. Confirm the `App Overview` dashboard is present.
4. Confirm the application endpoints respond:
   - `GET /healthz`
   - `GET /readyz`
   - `GET /metrics`
5. Confirm Prometheus reports these targets as healthy:
   - `storefront-app`
   - `alloy`
   - `loki`
   - `otel-collector`
   - `tempo`

## Alert Guide

### `AppDown`

- Meaning: Prometheus cannot scrape the storefront service.
- First checks:
  - `docker compose ps`
  - `curl http://localhost:8001/healthz`
  - Grafana dashboard `App Up` stat
- Recovery:
  - restart the app container or fix the service startup path

### `ReadinessOverrideActive`

- Meaning: the failure drill has intentionally forced the app into a not-ready state.
- First checks:
  - `curl http://localhost:8001/readyz`
  - `curl http://localhost:8001/admin/faults`
- Recovery:
  - `make reset-faults`

### `HighCheckoutErrorRate`

- Meaning: the rolling 5 minute checkout error ratio is above `5%`.
- First checks:
  - dashboard `Checkout Error Ratio`
  - recent Loki log lines for `checkout request failed`
  - traces in Tempo for slow or failing checkout spans
- Recovery:
  - inspect current fault injection config
  - reset the injected error rate
  - verify the ratio trends down before closing the incident

### `HighCheckoutLatencyP95`

- Meaning: checkout p95 exceeded `750ms`.
- First checks:
  - dashboard `Checkout P95`
  - injected latency gauge
  - Tempo trace waterfall for `checkout`, `inventory-check`, `payment-authorization`, and `fulfillment-estimate`
- Recovery:
  - `make reset-faults`
  - confirm p95 returns below threshold

### `TelemetryPipelineDegraded`

- Meaning: one of `alloy`, `loki`, `otel-collector`, or `tempo` is unhealthy from Prometheus' perspective.
- First checks:
  - `docker compose ps`
  - Prometheus `up{job=~"alloy|otel-collector|loki|tempo"}`
  - Grafana datasource health
- Recovery:
  - restart the degraded component
  - verify logs still arrive in Loki and traces still resolve in Tempo

## Drill Commands

```bash
make drill-latency
make drill-errors
make drill-readiness
make reset-faults
```

Default drill behaviors:

- latency drill injects `900ms`
- error drill injects `30%`
- readiness drill forces `503` on `/readyz`

## Verify Recovery

1. `make reset-faults`
2. Confirm `GET /readyz` returns `200`.
3. Confirm `injected_latency_ms`, `injected_error_rate`, and `readiness_override_active` are all back to zero.
4. Confirm the dashboard returns to baseline.
5. Confirm new traces still appear in Tempo after the incident is resolved.
