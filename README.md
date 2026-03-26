# Observability SRE Lab

This repository demonstrates a production-minded observability stack around a small checkout service. The goal is to show that I can instrument an application, ship logs and traces, define useful service-level objectives, respond to incidents, and explain the operational tradeoffs clearly.

## What This Repo Shows

- Prometheus metrics and recording rules for request rate, error ratio, and p95 latency
- Grafana dashboards with metrics, logs, and trace-to-log correlation
- Loki log aggregation shipped with Grafana Alloy
- Tempo tracing through the OpenTelemetry Collector
- Alert rules for availability, latency, error rate, readiness, and telemetry pipeline health
- Failure drills that let me simulate latency, error-rate, and readiness incidents on demand

## Architecture

The stack is intentionally self-contained and runs locally with Docker Compose:

- `app`: FastAPI storefront service with Prometheus metrics, JSON logs, and OpenTelemetry spans
- `load-generator`: steady background traffic to keep the lab interesting
- `alloy`: file-based log shipping into Loki
- `prometheus`: metrics scraping, recording rules, and alert evaluation
- `alertmanager`: alert routing sink for local drills
- `otel-collector`: OTLP trace receiver and exporter to Tempo
- `tempo`: distributed tracing backend
- `grafana`: dashboards and cross-signal investigation

More detail is in `docs/architecture.md`.

## Quick Start

```bash
make up
```

Open these endpoints after the stack is ready:

- App: `http://localhost:8001`
- Prometheus: `http://localhost:9091`
- Grafana: `http://localhost:3001`
- Loki API: `http://localhost:3101`
- Tempo API: `http://localhost:3201`
- Alertmanager: `http://localhost:9094`

Grafana uses the default local credentials: `admin` / `admin`.

## Useful Commands

```bash
make verify
make drill-latency
make drill-errors
make drill-readiness
make reset-faults
make down
```

## Failure Drill Flow

1. Start the lab with `make up`.
2. Open the `App Overview` dashboard in Grafana.
3. Inject a failure:
   - `make drill-latency`
   - `make drill-errors`
   - `make drill-readiness`
4. Watch the metrics, logs, and traces converge on the same incident.
5. Reset the lab with `make reset-faults`.

The operational runbook is in `docs/runbook.md`, and the example postmortem is in `docs/postmortem.md`.

## SLOs

This lab uses user-facing SLIs rather than relying only on infrastructure health:

- Success ratio objective: `99.5%` successful checkout requests over a month
- Latency objective: `p95 < 750ms` for checkout traffic
- Telemetry pipeline objective: `99%` healthy pipeline components over time

The exact definitions and reasoning are in `docs/sli-slo.md`.

## Engineering Notes

- I chose `Grafana Alloy` for log shipping because `Promtail` is EOL in 2026.
- The OpenTelemetry Collector stays separate from Alloy so the trace path is explicit and easy to explain in interviews.
- Loki is pinned to `3.5.1` because `3.5.0` produced structured-metadata ingestion noise during validation.

## Repo Layout

```text
app/                     FastAPI service, tests, and container image
alerts/                  Prometheus recording and alerting rules
alloy/                   Grafana Alloy log shipping config
grafana/                 Provisioned datasources and dashboards
loki/                    Loki config
otel-collector/          OpenTelemetry Collector config
tempo/                   Tempo config
scripts/                 Failure drills and reproducible verification
docs/                    Architecture, SLOs, runbook, and postmortem
```
