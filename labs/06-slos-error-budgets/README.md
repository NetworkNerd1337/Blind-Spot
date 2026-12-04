# Lab 06 — SLOs & Error Budgets

## Goal

Stop alerting on thresholds you made up, and start
alerting on the promise you made. An SLO turns "the
service should be fast" into a number, an error budget
turns that number into a policy, and burn-rate alerts
turn the policy into pages that fire only when the
promise is actually at risk.

Start the load generator first: `bash tools/load-gen.sh 300 2 &`

## 1. The promise

Pick the track endpoint — `GET /parcels/<parcel_id>`.
It is the request users care about most: "where is my
parcel?"

**SLI 1 — availability.** The share of track requests
that do not fail with a 5xx, over a rolling window.
**Objective: 99.5%.**

**SLI 2 — latency.** The p95 of track requests.
**Objective: under 300ms.**

99.5% availability over 30 days leaves an error
budget of 0.5% — about **3 hours 36 minutes** of
badness per month. Spend it on deploys, on faults, on
whatever breaks; when it is gone, the policy is to
stop shipping features and fix reliability instead.
That is the whole point of the budget: it makes the
trade-off between speed and stability a number, not
an argument.

## 2. The recording rules

Open `observability/prometheus/rules/slo.yml`. Three
recording rules compute the SLIs continuously, so the
alerts — and your dashboards — can read precomputed
numbers instead of re-running the math:

- `slo:parcelpost_track_availability:ratio_rate5m`
- `slo:parcelpost_track_availability:ratio_rate30m`
- `slo:parcelpost_track_latency_p95:5m`

Query them in Prometheus to see them working:

```promql
slo:parcelpost_track_availability:ratio_rate5m
```

While the stack is healthy this reads `1`. The
latency one reads a small number of seconds — under
0.3 if the objective is being met.

**A note on the windows.** In production these
windows are 1 hour and 6 hours. Here they are 5
minutes and 30 minutes. A 1-hour window cannot burn
inside a lab session, so the lab would have nothing
to watch. The math is identical; only the clock is
faster. If you copy these rules into a real system,
put the real windows back.

## 3. Burn-rate alerts

Two alerts watch the budget burn:

- **ParcelPostErrorBudgetFastBurn** — availability
  below 92.8% over 5 minutes. That is the budget
  burning **14.4 times** faster than allowed: at that
  rate the month's budget is gone in about two days.
  Severity: page.
- **ParcelPostErrorBudgetSlowBurn** — availability
  below 99% over 30 minutes. The budget burning
  twice as fast as allowed. Severity: ticket — a
  conversation, not a page.

The numbers are not arbitrary: 92.8% is
`1 - 14.4 × 0.005`, and 99% is `1 - 2 × 0.005`. The
0.005 is the budget. Change the objective and the
thresholds move with it — that is why the budget is
written down in the file, not just implied.

## 4. Burn the budget

```bash
curl -s -X POST http://127.0.0.1:8000/faults \
  -H 'Content-Type: application/json' \
  -d '{"error_rate": 0.5}'
```

Half of all track requests now fail. Watch the
recording rule:

```promql
slo:parcelpost_track_availability:ratio_rate5m
```

It falls toward 0.5. Within about a minute,
ParcelPostErrorBudgetFastBurn fires — and, if you
look at the pager, it pages. The slow-burn alert
stays quiet: over 30 minutes the damage is not big
enough yet. That is the two alerts doing different
jobs: one catches the cliff, the other catches the
slow leak.

Clear the fault:

```bash
curl -s -X POST http://127.0.0.1:8000/faults \
  -H 'Content-Type: application/json' \
  -d '{"error_rate": 0}'
```

## 5. The cost lesson

Everything you have built costs something: disk for
retention, memory for series, attention for alerts.

- **Retention:** Prometheus keeps 7 days here
  (`--storage.tsdb.retention.time=7d`). A laptop
  does not need more, and every extra day is disk.
- **Cardinality:** count the series a label creates.
  `handler` has a handful of values because it is a
  route template. If it were a parcel ID, every parcel
  would be a new series, forever. That is how a
  metrics bill (or a laptop) dies.
- **What to drop:** if a metric is never graphed, never
  alerted on, and never asked about in an incident,
  stop collecting it. Observability you do not use is
  cost without value.

## Check your work

- [ ] `slo:parcelpost_track_availability:ratio_rate5m` reads 1 while healthy.
- [ ] You can work out the monthly budget in minutes from the 99.5% objective.
- [ ] With the error fault on, the fast-burn alert fired and the slow-burn alert did not.
- [ ] You cleared the fault and availability recovered toward 1.
- [ ] You can explain why the lab windows are 5m/30m and what they would be in production.
- [ ] You can explain why `handler` is a route template and not a parcel ID.

Next: [Capstone — Everything's Green, Users Are Angry](../capstone/README.md)
