# SLI And SLO Definitions

## Why These Indicators

This lab uses user-facing service indicators for the checkout path. Infrastructure health still matters, but `up == 1` is not enough on its own. A service can be technically reachable while still being too slow or too error-prone for users.

## Primary SLIs

### Checkout Success Ratio

- Definition: successful checkout requests divided by total checkout requests
- Prometheus expression: `1 - checkout_error_ratio:5m`
- Why it matters: this is the closest local proxy to user-visible availability

### Checkout Error Ratio

- Definition: failed checkout requests divided by total checkout requests
- Prometheus expression: `checkout_error_ratio:5m`
- Why it matters: it captures degraded behavior even when the app remains reachable

### Checkout Latency P95

- Definition: p95 response time for the checkout path
- Prometheus expression: `checkout_latency_p95_seconds:5m`
- Why it matters: high latency often shows up before outright failures

### Telemetry Pipeline Health

- Definition: health of `alloy`, `loki`, `otel-collector`, and `tempo`
- Prometheus expression: `min(up{job=~"alloy|otel-collector|loki|tempo"})`
- Why it matters: during an incident, losing the observability pipeline is its own operational problem

## Service Level Objectives

### Availability Objective

- Objective: `99.5%` successful checkout requests over a rolling month
- Error budget: `0.5%`
- Monthly error budget at 30 days: `216 minutes`

### Latency Objective

- Objective: `p95 < 750ms` for the checkout path
- Evaluation window: rolling `5 minute` windows
- Practical meaning: the system can tolerate some slow requests, but not a sustained degraded median experience

### Telemetry Objective

- Objective: `99%` healthy telemetry pipeline components over time
- Practical meaning: investigation tooling should be available during most incidents, not only during steady state

## Fast Detection vs SLO Measurement

I still alert on `AppDown` because it is a fast detector, but I do not use it as the main user-facing availability SLI. For interviews, this is one of the key design choices in the repo: detectors and SLIs are related, but they are not the same thing.
