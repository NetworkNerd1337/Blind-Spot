# Lab 06 — SLOs & Error Budgets

Stop alerting on thresholds you made up, and start
alerting on the promise you made.

## The ideas

- **SLI:** what you measure. Here: the share of track
  requests that do not 5xx, and their p95 latency.
- **SLO:** the promise. 99.5% availability, p95 under
  300ms.
- **Error budget:** what is left when the promise is
  kept. 0.5% over 30 days is about 3 hours 36 minutes
  of badness per month. When it is gone, the policy is
  to stop shipping features and fix reliability.
- **Burn-rate alerts:** fast burn (14.4x — page) and
  slow burn (2x — ticket) do different jobs. One
  catches the cliff, the other catches the slow leak.
- **Windows are compressed for the lab:** 5m/30m
  instead of the production 1h/6h. The math is
  identical; only the clock is faster.
- **Cost:** retention, cardinality, and what to drop.
  Observability you do not use is cost without value.

## The rules

`observability/prometheus/rules/slo.yml` computes the
SLIs as recording rules (`slo:parcelpost_track_availability:ratio_rate5m`
and friends) and alerts on the burn rate. Query a
recording rule in Prometheus while healthy: it reads
`1`. With the error fault on, it falls toward 0.5 and
the fast-burn alert fires.

Full steps and the checklist are in
[labs/06-slos-error-budgets/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/06-slos-error-budgets/README.md).

Next: [Capstone](Capstone)
