# Lab 03 — Logs

## Goal

Learn to read logs the way Loki wants them read: pick
a stream by its labels, then search the text. And learn
the two things that make logs useful in an incident —
structure, and the trace ID that ties a log line to the
request that produced it.

Start the load generator first: `bash tools/load-gen.sh 300 2 &`

## 1. Labels first, text second

In Grafana, go to **Explore**, pick the **Loki**
datasource, and run:

```logql
{service_name="parcelpost-web"}
```

That is the whole shape of a LogQL query: the part in
braces picks *streams* by their labels, and everything
after it filters lines. Loki indexes labels, not log
text — the braces do the fast work, and the text search
only runs on the streams that survive.

Now narrow it:

```logql
{service_name="parcelpost-web"} |= "parcel.created"
```

`|=` keeps only lines containing that string. You
should see one line per parcel the load generator
created. Each line is one JSON object:

```json
{"timestamp":"...","level":"INFO","service":"parcelpost-web","event":"parcel.created","trace_id":"...","span_id":"...","parcel_id":"PP-1042","destination":"Denver","price_usd":9.4}
```

The `trace_id` is the point. Every log line from a
request carries the ID of the trace that request
belongs to. Copy one and keep it — step 3 uses it.

## 2. Parse the JSON

A wall of JSON is readable; parsed JSON is queryable.
Append a parser:

```logql
{service_name="parcelpost-web"} | json | level="ERROR"
```

`| json` pulls the fields out of each line, and then
`level="ERROR"` is a filter on a *field*, not a text
search. Right now this should return nothing — the
app is healthy. Change it:

```bash
curl -s -X POST http://127.0.0.1:8002/faults \
  -H 'Content-Type: application/json' \
  -d '{"degraded": true}'
```

Wait ten seconds, run the query again — this time
against the labels service:

```logql
{service_name="parcelpost-labels"} | json | level="ERROR"
```

ERROR lines, one per label print: `label.printer_jammed`.
The printer is "jammed", the labels come back degraded,
and the only place that fact exists is the logs. Clear
the fault when you have seen enough:

```bash
curl -s -X POST http://127.0.0.1:8002/faults \
  -H 'Content-Type: application/json' \
  -d '{"degraded": false}'
```

## 3. From a log line to a trace

Take the `trace_id` you copied in step 1. In Explore,
switch to the **Tempo** datasource and paste the ID
into the search box. You get the whole waterfall for
that request: web, then rates, then labels, with the
time each step took.

That link works the other way too. In a Loki log line,
the `traceID` is a clickable derived field — Grafana
turns it into a link to the same trace. And from a
span in Tempo, **Traces to logs** jumps back to the
log lines for that trace. Three pillars, one request.

## 4. The cardinality lesson

Labels are powerful and dangerous. A label with a
thousand values is a thousand streams; a label with a
million values is a Loki that falls over. That is why
nothing in this stack puts a parcel ID, a user ID, or
a trace ID into a *label*. They live in the log line,
where they are searchable but not indexed.

Check what the labels actually are:

```bash
curl -s http://127.0.0.1:3100/loki/api/v1/labels | python3 -m json.tool
```

You should see a short list: `service_name` and a
handful of others. If someone proposes adding
`parcel_id` as a label, this list is the argument
against it.

## Check your work

- [ ] `{service_name="parcelpost-web"}` returns log lines while the load generator runs.
- [ ] `{service_name="parcelpost-web"} |= "parcel.created"` shows one line per created parcel.
- [ ] `{service_name="parcelpost-labels"} | json | level="ERROR"` showed ERROR lines while the degraded fault was on, and none after you cleared it.
- [ ] You opened a trace from a log line's `trace_id`.
- [ ] You can explain why `trace_id` is a field in the log line and not a label.

Next: [Lab 04 — Alerts](../04-alerts/README.md)
