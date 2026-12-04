# Lab 03 — Logs

Learn to read logs the way Loki wants them read: pick
a stream by its labels, then search the text.

## The ideas

- **Labels first, text second.** Loki indexes labels,
  not log text. `{service_name="parcelpost-web"}`
  does the fast work; `|= "parcel.created"` only runs
  on the streams that survive.
- **Structure makes logs queryable.** `| json` pulls
  the fields out of each line, so `level="ERROR"` is a
  filter on a field, not a text search.
- **The trace ID joins logs to traces.** Every log
  line carries the `trace_id` of its request. From a
  log line you can open the trace; from a span you can
  jump back to the logs.
- **Cardinality.** A label with a thousand values is a
  thousand streams; a label with a million values is
  a Loki that falls over. Parcel IDs, user IDs, and
  trace IDs live in the log line, never in a label.

## Queries you will use

```logql
{service_name="parcelpost-web"}
{service_name="parcelpost-web"} |= "parcel.created"
{service_name="parcelpost-labels"} | json | level="ERROR"
```

The ERROR query is empty while the app is healthy —
and full of `label.printer_jammed` lines while the
degraded fault is on. That fault is the lesson: a
service can log errors and still return 200s, and no
metric will ever show you that.

Full steps and the checklist are in
[labs/03-logs/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/03-logs/README.md).

Next: [Lab 04 — Alerts](Lab-04-Alerts)
