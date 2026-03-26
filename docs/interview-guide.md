# Interview Guide

## What I Would Emphasize

- I made the lab self-contained so it can be cloned and run without depending on another local repo.
- I separated user-facing SLIs from low-level health checks instead of treating `up` as the whole observability story.
- I used failure drills to prove the alerts and dashboards are operational, not decorative.
- I kept logs, metrics, and traces connected so an investigation can move between signals quickly.

## Questions I Expect

### Why Grafana Alloy instead of Promtail

Promtail is EOL in 2026. I wanted the repo to reflect the tool choice I would make on a new project today.

### Why not send traces directly from the app to Tempo

I wanted the collector layer visible because it is a common production control point for routing, batching, enrichment, and future fan-out.

### Why is the availability objective based on success ratio

Because a healthy scrape target does not guarantee a healthy user experience. A service can be up and still be failing requests or violating latency objectives.

### How would I extend this in production

- add long-term metrics storage or remote write
- route Alertmanager notifications to Slack or PagerDuty
- add service dependency spans instead of synthetic internal spans only
- introduce multi-service traffic to make trace fan-out more realistic
