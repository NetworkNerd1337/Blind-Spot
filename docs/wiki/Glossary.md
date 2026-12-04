# Glossary

**Alert.** A rule that fires when a condition holds
for a while, routed to a human. See Lab 04.

**Burn rate.** How fast the error budget is being
spent, relative to the rate the SLO allows. 1x is
exactly on budget; 14.4x spends the month's budget in
about two days. See Lab 06.

**Cardinality.** The number of distinct label-value
combinations a metric or log stream has. High
cardinality is how a metrics bill — or a laptop —
dies. See Lab 03 and Lab 06.

**Counter.** A metric that only goes up. Graph its
`rate()`, never the counter itself. See Lab 01.

**Error budget.** What is left of an SLO after the
promise is kept: 100% minus the objective, over the
window. See Lab 06.

**Exemplar.** A trace ID attached to a metric sample,
linking an aggregate graph to one specific request.
See Lab 05.

**Gauge.** A metric that goes up and down. Graph it
directly. See Lab 01.

**Golden signals.** Latency, traffic, errors,
saturation — the four things a dashboard must show.
See Lab 02.

**Histogram.** A metric that counts observations inside
time bounds, so percentiles can be computed. See Lab 01.

**Label.** A key-value pair attached to a metric series
or a log stream. Labels are indexed; choose few, and
low-cardinality. See Lab 01 and Lab 03.

**LogQL.** Loki's query language: labels in braces to
pick streams, then filters on the text. See Lab 03.

**OTLP.** OpenTelemetry Protocol — the wire format the
apps and the collector use for traces and logs.

**PromQL.** Prometheus's query language. See Lab 01.

**Recording rule.** A PromQL query Prometheus evaluates
on a schedule and stores as a new metric. See Lab 06.

**RED.** Rate, Errors, Duration — the golden signals
for request-driven services. See Lab 02.

**Silence.** An Alertmanager mute for an alert, with
an expiry. A silence is not a fix. See Lab 04.

**SLI / SLO.** Service-level indicator (what you
measure) and objective (the promise). See Lab 06.

**Span.** One unit of work inside a trace, with a
start, a duration, and attributes. See Lab 05.

**Trace.** The tree of spans for one request across
services, joined by the `traceparent` header. See
Lab 05.

**TraceQL.** Tempo's query language for finding
traces. See Lab 05.

Next: [Troubleshooting](Troubleshooting)
