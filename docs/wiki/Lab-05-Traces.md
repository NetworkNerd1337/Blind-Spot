# Lab 05 — Traces

Follow one request through three services and find
out where its time actually goes. Metrics told you
*that* requests are slow; traces tell you *which*
service made them slow.

## The ideas

- **Auto-instrumentation** wraps Flask and the
  `requests` library: every request gets a span, every
  outgoing call gets a child span.
- **The `traceparent` header** stitches three
  services' spans into one trace.
- **One manual span** — `quote-and-label` in `web` —
  names the unit of work you actually care about.
  Auto-instrumentation gives you the shape; a manual
  span gives you the name.
- **Exemplars** join a metric sample to a trace: a
  slow sample on the latency graph links straight to
  the waterfall that explains it.

## Queries you will use

```traceql
{service.name="parcelpost-web"}
```

Open a trace, read the waterfall: web, then
`quote-and-label`, then rates and labels underneath.
(A trace with a single span was a read — open
another one; creations have the full waterfall.)
With the labels fault on, the labels span is two
seconds long and everything else is milliseconds.
The span *is* the diagnosis.

Full steps and the checklist are in
[labs/05-traces/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/05-traces/README.md).

Next: [Lab 06 — SLOs & Error Budgets](Lab-06-SLOs-and-Error-Budgets)
