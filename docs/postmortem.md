# Example Postmortem

## Incident

The application stopped responding and Prometheus marked the target down.

## Impact

- the service became unavailable
- the dashboard reflected the outage
- the alert rule detected the issue

## Root Cause

For the MVP, simulate a container stop or bad deployment to create a clean incident narrative.

## Follow-Up

- add more service-level metrics
- improve alert routing
- create a rollback checklist
