# Lab 01 — Metrics & PromQL

Learn to read the numbers the stack is already
producing: how much traffic, how much of it is
failing, how slow it is, and how busy the machine is.

## The ideas

- **Counters** only go up. Never graph one directly —
  graph its `rate()`.
- **Histograms** count requests inside time bounds.
  `histogram_quantile()` turns them into percentiles.
- **Gauges** go up and down. Graph them directly.
- **Labels** are the point of Prometheus — and the
  danger. `handler` is a route template, not a parcel
  ID, because a label with a million values is an
  outage.

## Queries you will use

```promql
sum(rate(http_requests_total{job="parcelpost-web"}[1m]))
sum by (status) (rate(http_requests_total{job="parcelpost-web"}[1m]))
histogram_quantile(0.95,
  sum by (le) (rate(http_request_duration_seconds_bucket{job="parcelpost-web"}[1m]))
)
100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)
```

Averages lie; percentiles say how slow the slow ones
are. And a 1-minute `rate()` window keeps reporting
the last minute of traffic after the load stops — the
scrape interval and the range window working together.

Full steps and the checklist are in
[labs/01-metrics-promql/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/01-metrics-promql/README.md).

Next: [Lab 02 — Dashboards](Lab-02-Dashboards)
