# Lab 04 — Alerts

## Goal

Make the stack tell you when something is wrong —
for real, not as a theory. You will fire a genuine
alert, watch it travel from Prometheus to Alertmanager
to the pager, silence it, and then add one more rule
of your own.

Start the load generator first: `bash tools/load-gen.sh 300 2 &`

## 1. Read the rules before you fire one

Open http://127.0.0.1:9090 and go to **Status →
Rules**. Three rules are loaded from
`observability/prometheus/rules/alerts.yml`. Read them
there, then read the file. Each rule is a symptom:

- **ParcelPostHighErrorRate** — more than 10% of web
  requests failing with 5xx over 2 minutes, for 30
  seconds. Severity: page.
- **ParcelPostHighLatency** — p95 over 500ms for a
  minute. Severity: warning.
- **ParcelPostInstanceDown** — a scrape target
  answering 0 for a minute. Severity: page.

Note the `for:` on each one. An alert does not fire
the instant its condition is true — it sits in
*pending* for that long first. That is the difference
between an alert and a flapping graph: a one-second
blip should not wake anyone.

## 2. Fire one

Break the web service's error rate:

```bash
curl -s -X POST http://127.0.0.1:8000/faults \
  -H 'Content-Type: application/json' \
  -d '{"error_rate": 1.0}'
```

Every request now fails. Watch **Status → Rules**
again: ParcelPostHighErrorRate goes from inactive to
pending, and after 30 seconds to firing. Then open
the pager at http://127.0.0.1:8081/ — the alert is
there, with its summary and severity. And in
Alertmanager at http://127.0.0.1:9093/ you can see
the alert grouped under its receiver.

The path was: Prometheus evaluated the rule →
Alertmanager received the firing alert → the webhook
receiver posted it to the pager. Three hops, each one
visible.

## 3. Silence it — then fix the cause

A silence is not a fix; it is a promise that someone
is handling it. In Alertmanager, open the alert and
create a silence for 30 minutes. The pager stops
getting repeats (the `repeat_interval` is 5 minutes,
so you would otherwise see the same alert again).

Now fix the cause:

```bash
curl -s -X POST http://127.0.0.1:8000/faults \
  -H 'Content-Type: application/json' \
  -d '{"error_rate": 0}'
```

The alert goes back to inactive once the 2-minute
rate window clears. The silence expires on its own.
If you silenced an alert and never fixed the cause,
the silence expiring is the system telling you so.

## 4. Add a rule of your own: the dead-man's switch

The three shipped rules all need traffic to fire.
What if the whole app goes quiet — no requests at
all? No error rate, no latency, nothing. The rules
stay green while the service is dead. The fix is an
alert that fires on *absence*.

Append this rule to `observability/prometheus/rules/alerts.yml`,
inside the `rules:` list:

```yaml
      - alert: ParcelPostNoTraffic
        expr: absent(http_requests_total{job="parcelpost-web"})
        for: 5m
        labels:
          severity: page
          service: parcelpost-web
        annotations:
          summary: "ParcelPost web has received no requests for 5 minutes"
          description: "No traffic at all usually means the load balancer, the ingress, or the service itself is gone — not that users stopped wanting parcels."
```

Reload Prometheus without restarting it:

```bash
curl -X POST http://127.0.0.1:9090/-/reload
```

Check **Status → Rules**: ParcelPostNoTraffic is
there, inactive. It will never fire while the load
generator runs — that is the point. It exists for the
day nothing arrives at all.

## 5. What makes an alert good

Three questions, asked about every rule before it
ships:

1. **Is it actionable?** Does the person paged know
   what to do first? "Error rate above 10%" points
   at the logs; "something is wrong" points nowhere.
2. **Is it a symptom or a cause?** Alert on what the
   user feels (errors, slowness), not on what you
   guess caused it. Causes belong in the runbook.
3. **Would you get woken for it?** If the answer is
   no, it is not a page — it is a ticket, or a
   dashboard panel, or nothing.

## Check your work

- [ ] You watched ParcelPostHighErrorRate go pending, then firing.
- [ ] The firing alert appeared on the pager at http://127.0.0.1:8081/.
- [ ] You created a silence in Alertmanager and can say how long it lasts.
- [ ] You cleared the fault and the alert went inactive.
- [ ] ParcelPostNoTraffic appears on Status → Rules after your reload.
- [ ] You can explain why `absent()` is the only way to catch a service that goes completely quiet.

Next: [Lab 05 — Traces](../05-traces/README.md)
