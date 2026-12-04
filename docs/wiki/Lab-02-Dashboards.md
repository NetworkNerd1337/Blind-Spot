# Lab 02 — Dashboards

Build the dashboard you will actually look at during
an incident: the golden signals for ParcelPost — rate,
errors, duration — plus the saturation signals that
tell you why.

## The ideas

- **Golden signals:** latency, traffic, errors,
  saturation. (RED is the same idea for
  request-driven services: Rate, Errors, Duration.)
- **One panel, one question.** A panel that answers
  two questions answers neither.
- **Dashboard as code.** The finished dashboard ships
  in the repo at `labs/02-dashboards/parcelpost-golden-signals.json`.
  A dashboard that only exists in someone's Grafana
  dies with their laptop.
- **Variables** make panels reusable: one `$job`
  dropdown instead of an edit per panel.
- A dashboard and an alert that disagree about what
  "bad" means is worse than no dashboard at all — the
  error-rate panel's red line is 10%, the same number
  Lab 04's alert uses.

## The six panels

Request rate, error rate, latency p50/p95/p99,
requests in flight, process CPU, node memory used —
all from the PromQL in Lab 01, with `$job` in place
of a hardcoded service name.

Full steps and the checklist are in
[labs/02-dashboards/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/02-dashboards/README.md).

Next: [Lab 03 — Logs](Lab-03-Logs)
