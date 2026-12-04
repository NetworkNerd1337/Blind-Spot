# The Reference Network

One Docker Compose stack for the whole series, running
on your laptop. Eleven containers, one network, three
signals.

```
flowchart LR
    classDef box fill:#1A1A1A,stroke:#4ADE80,color:#F5F1E8
    classDef svc fill:#1B2A4A,stroke:#38BDF8,color:#F5F1E8
    A[Your laptop] --> B[Docker Compose] --> C[observability network]
    C --> D[Grafana :3000]:::svc
    C --> E[Prometheus :9090]:::svc
    C --> F[Loki :3100]:::svc
    C --> G[Tempo :3200]:::svc
    C --> H[OTel Collector]:::svc
    C --> I[Alertmanager :9093]:::svc
    C --> J[ParcelPost web :8000]:::svc
    C --> K[ParcelPost rates :8001]:::svc
    C --> L[ParcelPost labels :8002]:::svc
    class A,B,C box
```

## The three signals, and who owns each

| Signal | Path | Owner |
| --- | --- | --- |
| Metrics | App `/metrics` → Prometheus scrapes | Prometheus |
| Logs | App → OTLP → Collector → Loki | Loki |
| Traces | App → OTLP → Collector → Tempo | Tempo |

Metrics are scraped by Prometheus directly; traces and
logs flow through the collector. Each piece has exactly
one owner — that split is itself a teaching point (see
Lab 01).

## The services

| Service | Image | Port | What it does |
| --- | --- | --- | --- |
| grafana | grafana/grafana:13.3.2 | 3000 | Dashboards, alerting, Explore |
| prometheus | prom/prometheus:v3.16.0 | 9090 | Metrics, PromQL, alert rules |
| loki | grafana/loki:3.7.11 | 3100 | Log storage, LogQL |
| tempo | grafana/tempo:3.1.1 | 3200 | Trace storage, TraceQL |
| otel-collector | otel/opentelemetry-collector-contrib:0.166.0 | — | OTLP intake for traces and logs |
| alertmanager | prom/alertmanager:v0.35.1 | 9093 | Alert routing, silences |
| pager | built from services/ | 8081 | Webhook receiver — alerts land here |
| web | built from services/ | 8000 | ParcelPost user-facing API |
| rates | built from services/ | 8001 | Shipping-rate quotes |
| labels | built from services/ | 8002 | Label printing |
| node-exporter | prom/node-exporter:v1.13.1 | — | Host CPU, memory, disk |

Every published port binds to 127.0.0.1 only. The
collector's OTLP ports (4317/4318) are not published:
only the app services talk to the collector, inside
the compose network.

## ParcelPost

A small parcel-tracking service. `web` takes requests,
asks `rates` for a quote, asks `labels` to print a
label — so every parcel creation is a three-service
trace. State is in-memory with a seed file; the focus
is telemetry, not database ops. Faults are injected
through a `/faults` endpoint on each service
(latency, error rate, CPU burn, degraded mode).

## The data flow, end to end

1. You (or the load generator) hit `web`.
2. `web` calls `rates` and `labels`; the trace
   context travels in the `traceparent` header.
3. Each service records Prometheus metrics on
   `/metrics`, writes structured JSON logs with the
   trace ID, and exports spans to the collector.
4. Prometheus scrapes the metrics. The collector
   sends traces to Tempo and logs to Loki.
5. Grafana reads all three. Alertmanager watches
   Prometheus's rules and posts firing alerts to the
   pager.

Next: [Lab 00 — Setup](Lab-00-Setup)
