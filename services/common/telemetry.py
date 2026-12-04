"""Shared telemetry for the ParcelPost services.

Every service gets the same three signals from this
module:

- Prometheus metrics (RED): request rate, errors, and a
  duration histogram, exposed on /metrics.
- Structured JSON logs with trace IDs, written to stdout
  and sent to Loki through the OpenTelemetry Collector.
- OpenTelemetry traces, exported to the collector over
  OTLP/HTTP, with context propagated to downstream
  services so one request is one trace.

Faults live here too, so every service breaks the same
way. A fault never touches /health, /metrics, or
/faults itself — the service has to stay observable and
controllable while it is broken, or there is nothing to
learn from.
"""
import json
import logging
import os
import random
import threading
import time
from datetime import datetime, timezone

from flask import Flask, Response, jsonify, request
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.logging.handler import LoggingHandler
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

# Faults are process-local on purpose: each service
# breaks independently, and clearing a fault is a POST
# to that service. Keys are the only ones /faults
# accepts; anything else in a POST body is ignored.
FAULTS = {
    "latency_ms": 0,
    "error_rate": 0.0,
    "cpu_burn": False,
    "degraded": False,
}

# Endpoints faults never touch: the service must stay
# observable (/metrics), healthy-looking to anything
# that is not the fault itself (/health), and
# controllable (/faults) while it is broken.
FAULT_EXEMPT = {"/health", "/metrics", "/faults"}

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "handler", "status"],
)
DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "handler"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)
IN_FLIGHT = Gauge(
    "http_requests_in_flight",
    "HTTP requests currently being handled",
)


def _cpu_burn_loop():
    # Burns one core while the cpu_burn fault is set.
    # The loop body is deliberately empty — the work is
    # the spinning itself. When the fault clears, the
    # thread sleeps instead of spinning.
    while True:
        if FAULTS["cpu_burn"]:
            pass
        else:
            time.sleep(0.05)


# Providers created by _init_telemetry, so tests can shut
# them down (stopping the background export threads)
# instead of waiting out their retry backoff.
_TELEMETRY_PROVIDERS = []


def shutdown_telemetry():
    """Shut down every provider this module created.

    Only the tests use this — the services run until the
    container stops. Without it, a test process waits
    on the exporters' retry backoff after the last
    assertion has already passed.
    """
    for provider in _TELEMETRY_PROVIDERS:
        try:
            provider.shutdown()
        except Exception:
            pass
    _TELEMETRY_PROVIDERS.clear()


def log_event(logger, level, event, **fields):
    """Log one structured event as a single JSON line.

    The same line goes to stdout and, through the OTLP
    logging handler, to Loki. It carries the trace and
    span IDs of the request in flight, when there is
    one — that is what makes a log line joinable to its
    trace. Compact separators keep the JSON short and
    keep the trace_id in a form Grafana's derived-field
    regex can match.
    """
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "service": logger.name,
        "event": event,
    }
    context = trace.get_current_span().get_span_context()
    if context.is_valid:
        payload["trace_id"] = format(context.trace_id, "032x")
        payload["span_id"] = format(context.span_id, "016x")
    payload.update(fields)
    line = json.dumps(payload, separators=(",", ":"))
    getattr(logger, level.lower())(line)


def _init_telemetry(service_name):
    endpoint = os.environ.get(
        "OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4318"
    )
    resource = Resource.create({"service.name": service_name})

    provider = TracerProvider(resource=resource)
    provider.add_span_processor(
        BatchSpanProcessor(
            OTLPSpanExporter(endpoint=endpoint + "/v1/traces")
        )
    )
    trace.set_tracer_provider(provider)
    _TELEMETRY_PROVIDERS.append(provider)

    logger_provider = LoggerProvider(resource=resource)
    logger_provider.add_log_record_processor(
        BatchLogRecordProcessor(
            OTLPLogExporter(endpoint=endpoint + "/v1/logs")
        )
    )
    _TELEMETRY_PROVIDERS.append(logger_provider)
    logger = logging.getLogger(service_name)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    # No formatter: log_event already hands this handler
    # a finished JSON line. A formatter here would wrap
    # JSON in more text and break the LogQL `| json`
    # parsing the labs rely on.
    logger.addHandler(logging.StreamHandler())
    logger.addHandler(
        LoggingHandler(level=logging.INFO, logger_provider=logger_provider)
    )
    # Werkzeug's access logs are noise in Loki. Errors
    # from the framework still come through.
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    return logger


def _handler_label():
    rule = request.url_rule
    if rule is None:
        return "unknown"
    return rule.rule


def _apply_faults():
    if request.path in FAULT_EXEMPT:
        return None
    latency = FAULTS["latency_ms"]
    if latency:
        time.sleep(latency / 1000.0)
    if FAULTS["error_rate"] and random.random() < FAULTS["error_rate"]:
        return jsonify({"error": "injected fault: failing this request"}), 500
    return None


def create_service(service_name):
    """Build a Flask app with telemetry already wired in.

    Registers /health, /metrics, and /faults, instruments
    Flask and outgoing requests, and starts the CPU-burn
    thread (idle until the fault is set). The caller adds
    its own routes and runs the app.
    """
    logger = _init_telemetry(service_name)
    app = Flask(service_name)
    FlaskInstrumentor().instrument_app(app)
    RequestsInstrumentor().instrument()

    burn_thread = threading.Thread(target=_cpu_burn_loop, daemon=True)
    burn_thread.start()

    @app.before_request
    def _before():
        request._blindspot_start = time.monotonic()
        IN_FLIGHT.inc()
        fault_response = _apply_faults()
        if fault_response is not None:
            return fault_response

    @app.after_request
    def _after(response):
        duration = time.monotonic() - getattr(
            request, "_blindspot_start", time.monotonic()
        )
        IN_FLIGHT.dec()
        method = request.method
        handler = _handler_label()
        REQUESTS.labels(
            method=method, handler=handler, status=str(response.status_code)
        ).inc()
        # Exemplars join a metric sample to a trace: the
        # duration observation carries the trace ID of
        # this request, so a slow sample in Prometheus
        # links straight to its waterfall in Tempo.
        exemplar = None
        context = trace.get_current_span().get_span_context()
        if context.is_valid:
            exemplar = {"trace_id": format(context.trace_id, "032x")}
        DURATION.labels(method=method, handler=handler).observe(
            duration, exemplar=exemplar
        )
        return response

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": service_name})

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    @app.get("/faults")
    def get_faults():
        return jsonify(FAULTS)

    @app.post("/faults")
    def set_faults():
        data = request.get_json(force=True, silent=True) or {}
        if "latency_ms" in data:
            FAULTS["latency_ms"] = max(0, min(10000, int(data["latency_ms"])))
        if "error_rate" in data:
            FAULTS["error_rate"] = max(0.0, min(1.0, float(data["error_rate"])))
        if "cpu_burn" in data:
            FAULTS["cpu_burn"] = bool(data["cpu_burn"])
        if "degraded" in data:
            FAULTS["degraded"] = bool(data["degraded"])
        log_event(
            logger, "INFO", "faults.updated",
            latency_ms=FAULTS["latency_ms"],
            error_rate=FAULTS["error_rate"],
            cpu_burn=FAULTS["cpu_burn"],
            degraded=FAULTS["degraded"],
        )
        return jsonify(FAULTS)

    return app, logger
