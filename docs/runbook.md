# Runbook

## Start The Lab

1. Change into this directory
2. Run `docker compose up --build`
3. Open Prometheus on port `9090`
4. Open Grafana on port `3000`

## Quick Checks

1. Confirm `up{job="devops-demo-app"}` returns `1`
2. Confirm the dashboard shows the app as healthy
3. Open `http://localhost:8000/metrics`

## Failure Drill

1. Stop the app container
2. Wait for the `AppDown` alert expression to fire
3. Restart the container
4. Document what changed and how you verified recovery
