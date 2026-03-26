# Example Postmortem

## Incident Summary

- Incident type: synthetic drill
- Incident: checkout latency and readiness degradation
- Detection: `HighCheckoutLatencyP95` followed by `ReadinessOverrideActive`
- Duration: 9 minutes

## Impact

- Checkout traffic remained partially available at first, but p95 latency crossed the user-facing threshold.
- The service later became not-ready for new traffic.
- Operators could still investigate through metrics, logs, and traces because the telemetry pipeline stayed healthy.

## Timeline

- `15:40` lab running normally with steady background traffic
- `15:41` latency drill applied with `900ms` injected delay
- `15:44` `HighCheckoutLatencyP95` moved into firing range
- `15:45` readiness override enabled to simulate a failed mitigation step
- `15:46` `ReadinessOverrideActive` became the dominant signal
- `15:49` failure state reset and recovery validation started

## Detection

The dashboard showed three corroborating signals:

- p95 latency rose sharply
- injected latency gauge reflected the drill state
- traces showed the checkout span stretching before the request completed

Logs in Loki confirmed the application still handled requests, and the readiness endpoint later switched to `503` when the readiness override was enabled.

## Root Cause

This incident was intentionally created through the fault injection endpoint. The simulated failure represented a downstream dependency slowdown, followed by an operator action that forced the application out of readiness. The useful operational lesson is not the synthetic root cause itself; it is whether the observability stack made the blast radius and recovery path obvious.

## What Went Well

- Metrics, logs, and traces all reflected the same incident
- The telemetry pipeline remained healthy during the service degradation
- Recovery was one command and easy to verify

## What Went Poorly

- The initial operator response worsened the situation by forcing readiness off
- Alert context alone was not enough; dashboard correlation was still required

## Follow-Up Actions

- add screenshots of the latency drill for the public README
- consider a faster-burn SLO alert for severe error spikes
- add a dedicated dashboard panel for telemetry pipeline health
