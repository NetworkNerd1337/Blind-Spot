# Lab 02 — Dashboards

## Goal

Build the dashboard you will actually look at during
an incident: the golden signals for ParcelPost — rate,
errors, duration — plus the saturation signals that
tell you *why*. And learn the discipline that keeps a
dashboard honest: every panel answers one question,
and the finished dashboard lives in the repo as code.

Start the load generator first: `bash tools/load-gen.sh 300 2 &`

## 1. The golden signals

Google's SRE book names four golden signals: latency,
traffic, errors, and saturation. If a dashboard shows
those four for a service, you can triage most incidents
from that one screen. (RED is the same idea for
request-driven services: Rate, Errors, Duration.)

In Grafana, create a dashboard (**Dashboards → New →
New dashboard**) called "ParcelPost — Golden Signals".
Add a variable first — it makes every panel reusable:

- **Dashboard settings → Variables → Add variable**
- Name: `job`, type: Query, data source: Prometheus
- Query: `label_values(http_requests_total, job)`
- Set the current value to `parcelpost-web`.

Now every panel can use `$job` instead of a hardcoded
service name, and switching services is a dropdown
instead of an edit.

## 2. The panels

Add six panels. Each one is one question.

**1. Request rate** (Time series)
```promql
sum(rate(http_requests_total{job="$job"}[1m]))
```
Unit: requests/sec. *Question: how much traffic is there?*

**2. Error rate** (Time series)
```promql
100 * (
  (sum(rate(http_requests_total{job="$job",status=~"5.."}[1m])) or vector(0))
  /
  sum(rate(http_requests_total{job="$job"}[1m]))
)
```
Unit: percent. *Question: how much of it is failing?*

The `or vector(0)` is load-bearing: on a healthy stack
there are no 5xx series at all, and a missing series is
not zero — without it the panel shows No data instead
of 0. Lab 01 explains why.

**3. Latency p50 / p95 / p99** (Time series, three queries)
```promql
histogram_quantile(0.5, sum by (le) (rate(http_request_duration_seconds_bucket{job="$job"}[1m])))
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{job="$job"}[1m])))
histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket{job="$job"}[1m])))
```
Unit: seconds. *Question: how slow are the slow ones?*

**4. Requests in flight** (Stat)
```promql
http_requests_in_flight{job="$job"}
```
*Question: is work piling up right now?*

**5. Process CPU** (Time series)
```promql
rate(process_cpu_seconds_total{job="$job"}[1m])
```
*Question: how much CPU is the service itself burning?*

**6. Node memory used** (Time series)
```promql
100 * (1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes))
```
Unit: percent. *Question: is the machine running out of room?*

Set a threshold on panel 2: a red line at 10% — the
same number the alert in Lab 04 uses. A dashboard and
an alert that disagree about what "bad" means is worse
than no dashboard at all.

## 3. Dashboard as code

The finished dashboard ships in this repo at
`parcelpost-golden-signals.json`. Compare yours with
it: **Dashboard settings → JSON Model** shows the JSON
of the dashboard you just built. The file in the repo
is the same dashboard, written out.

That is the point of this section: a dashboard that
only exists in someone's Grafana is a dashboard that
dies with their laptop. The JSON file is reviewable,
diffable, and restorable. If you ever need to load it
back in, **Dashboards → New → Import**, paste the
file, and pick the Prometheus datasource.

One warning: importing overwrites the dashboard you
built by hand. Export yours first if you want to keep
it (Dashboard settings → JSON Model → Copy to clipboard).

## Check your work

- [ ] The dashboard has a `$job` variable set to `parcelpost-web`.
- [ ] All six panels show data while the load generator runs.
- [ ] The error-rate panel reads 0 (no errors yet).
- [ ] The p99 latency is above the p95, and you can say why that is expected.
- [ ] The error-rate panel has a red threshold at 10%.
- [ ] You can open `parcelpost-golden-signals.json` and find the PromQL for panel 3.

Next: [Lab 03 — Logs](../03-logs/README.md)
