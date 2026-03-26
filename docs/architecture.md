# Architecture

## Signal Flow

```text
                    +-------------------+
                    |   load-generator   |
                    +---------+---------+
                              |
                              v
                    +-------------------+
                    | storefront app     |
                    | FastAPI + metrics  |
                    | JSON logs + spans  |
                    +----+-----------+---+
                         |           |
             Prometheus  |           | OTLP traces
               scrape    |           v
                         |   +-------------------+
                         |   | otel-collector    |
                         |   +---------+---------+
                         |             |
                         |             v
                         |   +-------------------+
                         |   | tempo             |
                         |   +-------------------+
                         |
   file logs             v
 +-----------+   +-------------------+
 | shared log |-->| alloy             |
 | volume     |   +---------+---------+
 +-----------+             |
                           v
                    +-------------------+
                    | loki              |
                    +---------+---------+
                              |
                              v
                    +-------------------+
                    | grafana           |
                    | metrics + logs    |
                    | trace correlation |
                    +-------------------+

                    +-------------------+
                    | prometheus        |
                    | rules + alerts    |
                    +---------+---------+
                              |
                              v
                    +-------------------+
                    | alertmanager      |
                    +-------------------+
```

## Design Choices

### Why Alloy For Logs

`Promtail` is EOL in 2026. `Grafana Alloy` is the current path I would choose for a new lab or internal platform baseline. Using it here makes the repo feel current instead of dated.

### Why Keep The OpenTelemetry Collector

I kept the OpenTelemetry Collector explicit even though Alloy can do more than log shipping. The separate collector keeps the trace path easy to explain:

- app emits OTLP spans
- collector receives and exports them
- Tempo stores and serves traces

That separation is useful in interviews because it mirrors how teams often roll out observability incrementally.

### Why User-Facing Metrics Matter More Than `up`

`up` is still valuable, but it only answers whether a scrape worked. This repo focuses on:

- success ratio
- error ratio
- p95 latency

Those are much closer to the experience a user or internal customer actually feels.

### Why Loki Is Pinned To 3.5.1

During validation, `grafana/loki:3.5.0` produced noisy structured-metadata ingestion errors for this file-log path. Pinning `3.5.1` removed the noise and kept the stack deterministic.
