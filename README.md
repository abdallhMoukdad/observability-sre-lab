# Observability SRE Lab

This project should demonstrate that you can operate and troubleshoot a running system, not just deploy one.

## Primary Outcome

Instrument the application, visualize health, define SLOs, and document incident response.

## Target Scope

- metrics with Prometheus
- dashboards with Grafana
- logs with Loki or another simple stack
- traces with OpenTelemetry
- alerting rules
- service health indicators
- SLO definitions
- one realistic incident simulation and postmortem

## Repo Standard

Add these later as you build:

- `docs/sli-slo.md`
- `docs/runbook.md`
- `docs/postmortem.md`
- `dashboards/`
- `alerts/`

## Interview Story

Be ready to explain:

- which signals mattered during an incident
- how alerts were tuned
- how you chose SLIs and SLOs
- what you changed after the postmortem
