# Lab 05 — Traces

## Goal

Follow one request through three services and find
out where its time actually goes. Metrics told you
*that* requests are slow; traces tell you *which*
service made them slow.

Start the load generator first: `bash tools/load-gen.sh 300 2 &`

## 1. How the traces get here

The three ParcelPost services are instrumented with
OpenTelemetry. Two layers do the work:

- **Auto-instrumentation** wraps Flask and the
  `requests` library: every incoming request gets a
  span, every outgoing HTTP call gets a child span,
  and the trace context travels in the `traceparent`
  header — that is what stitches three services'
  spans into one trace.
- **One manual span** in `web`, called
  `quote-and-label`, wraps the two downstream calls
  in parcel creation. Auto-instrumentation gives you
  the shape; a manual span gives you the name for the
  unit of work you actually care about.

The spans go to the collector over OTLP/HTTP, and the
collector forwards them to Tempo. Nothing in the app
knows Tempo exists — the app only knows the collector.

## 2. Find a trace

In Grafana, go to **Explore**, pick the **Tempo**
datasource, and run this TraceQL query:

```
{service.name="parcelpost-web"}
```

You get a list of recent traces. Open one. The
waterfall shows the request span, then `quote-and-label`,
then the `rates` and `labels` spans underneath it.
Click a span: its attributes, its duration, its
start time.

If the trace you open has a single span, that was a
read — `GET /parcels/<parcel_id>` never calls the
other services, so its trace is one span. Open
another one. Parcel creations have the full
waterfall; reads don't.

Now search for a slow one. In the Tempo search tab,
set the duration filter to anything over 100ms and
run it. Most traces are fast; the slow ones stand out.

## 3. Make one slow — on purpose

Slow the labels service down:

```bash
curl -s -X POST http://127.0.0.1:8002/faults \
  -H 'Content-Type: application/json' \
  -d '{"latency_ms": 2000}'
```

Create a parcel:

```bash
curl -s -X POST http://127.0.0.1:8000/parcels \
  -H 'Content-Type: application/json' \
  -d '{"destination": "Miami", "weight_kg": 2}' | python3 -m json.tool
```

That request took about two seconds. Find its trace in
Tempo (search by duration again, or take the
`trace_id` from the logs — Lab 03 showed you how).
The waterfall names the culprit: the `labels` span is
two seconds long and everything else is milliseconds.
No guessing, no bisecting services one by one. The
span *is* the diagnosis.

Clear the fault:

```bash
curl -s -X POST http://127.0.0.1:8002/faults \
  -H 'Content-Type: application/json' \
  -d '{"latency_ms": 0}'
```

## 4. Exemplars: from a metric to a trace

Open your Lab 02 dashboard and look at the latency
panel. The p95 line is an aggregate — it cannot tell
you about any single request. But the histogram that
feeds it carries **exemplars**: slow samples are
tagged with the trace ID of the request that produced
them. In the panel, switch the visualization to show
exemplars (the small dots on the graph) and click one.
It opens the exact trace that was slow.

That is the join between pillars that matters most in
an incident: a metric says "something is slow", the
exemplar says "here is the one request to look at",
and the trace says why.

## Check your work

- [ ] `{service.name="parcelpost-web"}` in Tempo returns recent traces.
- [ ] You opened a trace and can name its spans in order: web → quote-and-label → rates + labels.
- [ ] With the labels fault on, a trace shows the labels span taking about 2 seconds.
- [ ] You cleared the fault and new traces are fast again.
- [ ] You can explain what the `traceparent` header does and why the manual `quote-and-label` span exists.
- [ ] You found an exemplar on the latency panel and it opened a trace.

Next: [Lab 06 — SLOs & Error Budgets](../06-slos-error-budgets/README.md)
