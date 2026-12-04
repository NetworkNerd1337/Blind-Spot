# Lab 01 — Metrics & PromQL

## Goal

Learn to read the numbers the stack is already
producing. By the end you can answer, from Prometheus
alone: how much traffic is there, how much of it is
failing, how slow is it, and how busy is the machine.

Make sure the load generator is running first —
`bash tools/load-gen.sh 300 2 &` — or the graphs will
be flat and the lesson will not land.

## 1. What a metric is

Open http://127.0.0.1:9090 and go to **Status →
Targets**. Every scrape target should say UP. Click
through to `http://127.0.0.1:8000/metrics` and look at
the raw text. Three families matter:

- `http_requests_total{method="GET",handler="/parcels/<parcel_id>",status="200"} 42`
  — a **counter**. It only ever goes up. You never
  graph a counter directly (the line just climbs);
  you graph its *rate of change*.
- `http_request_duration_seconds_bucket{le="0.5"}` —
  a **histogram**. The `_bucket` lines count how many
  requests finished within each time bound. The
  `_sum` and `_count` lines let PromQL compute
  averages and percentiles.
- `http_requests_in_flight` — a **gauge**. It goes up
  and down. Graph it directly.
- `up{job="parcelpost-web"}` — Prometheus's own
  metric: 1 if the last scrape worked, 0 if it did
  not. The cheapest health check in the system.

The labels in braces are the whole point of
Prometheus. `handler` is a *route template*
(`/parcels/<parcel_id>`), not a parcel ID — a label
with a thousand values is a thousand time series, and
a label with a million values is an outage. Lab 06
comes back to this.

## 2. Your first PromQL

In the Prometheus UI (**Graph**), run each query and
read the graph before moving on.

Request rate, all web traffic:

```promql
sum(rate(http_requests_total{job="parcelpost-web"}[1m]))
```

`rate()` takes the per-second change of the counter
over the last minute. `sum()` adds the label
combinations together. While the load generator runs
this should sit around 4 requests per second.

The same, split by status code:

```promql
sum by (status) (rate(http_requests_total{job="parcelpost-web"}[1m]))
```

Error rate as a percentage:

```promql
100 * (
  sum(rate(http_requests_total{job="parcelpost-web",status=~"5.."}[1m]))
  /
  sum(rate(http_requests_total{job="parcelpost-web"}[1m]))
)
```

`status=~"5.."` is a regex match: any status starting
with 5. Right now this should be 0 or empty — no
errors yet. Lab 04 changes that.

Empty is worth pausing on: Prometheus has no zero for
a series that does not exist. If nothing has returned
a 5xx, the `status=~"5.."` selector matches nothing,
and the whole expression returns nothing — not 0.
That is why a dashboard panel or a recording rule
built on this query shows No data on a healthy stack
instead of 0. The fix is `or vector(0)`, which says
"if the left side matches nothing, use a zero":

```promql
100 * (
  (sum(rate(http_requests_total{job="parcelpost-web",status=~"5.."}[1m])) or vector(0))
  /
  sum(rate(http_requests_total{job="parcelpost-web"}[1m]))
)
```

Lab 02's Error rate panel uses this form. Alert rules
do not need it — an alert whose expression matches
nothing simply stays quiet, which is what you want.

## 3. Latency percentiles

Averages lie. Averages hide the slow requests, and
the slow requests are the ones users complain about.
Percentiles say how slow the slow ones are:

```promql
histogram_quantile(0.95,
  sum by (le) (rate(http_request_duration_seconds_bucket{job="parcelpost-web"}[1m]))
)
```

That is the p95: 95% of requests finished faster than
this. Change `0.95` to `0.5` and `0.99` to see the
median and the p99. The p99 is always worse than the
p95, and the gap between them is where the interesting
problems live.

Try the same query against the labels service
(`job="parcelpost-labels"`). It should be much faster
— labels does almost no work. Remember that; the
capstone makes it slow.

## 4. The machine itself

`node_exporter` reports the host. How busy is the CPU:

```promql
100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)
```

How much memory is used:

```promql
100 * (1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes))
```

And one process, for comparison — how much CPU is the
web service itself burning:

```promql
rate(process_cpu_seconds_total{job="parcelpost-web"}[1m])
```

That last one is the saturation signal the capstone
uses. Right now it should be near zero. A spinning
fault will push it toward 1.0 — one whole core.

## 5. Why the graph is flat

Stop the load generator (`kill %1`, or wait for it to
finish) and watch the request-rate graph. It does not
drop to zero instantly — `rate()` over `[1m]` keeps
reporting the last minute of traffic until the window
slides past it. That is the scrape interval and the
range window working together: a 10-second scrape
means a new point every 10 seconds, and a 1-minute
window means each point summarises six scrapes. Short
windows are jumpy, long windows are slow to react.
Pick the window for the question you are asking.

## Check your work

- [ ] All targets are UP on Status → Targets.
- [ ] `sum(rate(http_requests_total{job="parcelpost-web"}[1m]))` is above zero while the load generator runs.
- [ ] The error-rate query returns 0 (or no data — no errors yet means no 5xx series exists, which is also an answer).
- [ ] The p95 query returns a number under 0.5 seconds.
- [ ] You can explain, in one sentence, why you never graph a counter directly.
- [ ] You can explain what `handler="/parcels/<parcel_id>"` is and why it is not a parcel ID.

Next: [Lab 02 — Dashboards](../02-dashboards/README.md)
