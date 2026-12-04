"""The pager — Alertmanager's webhook receiver.

Alertmanager POSTs every firing and resolved alert here.
This service keeps the last 100 and lists them at /,
so a learner can SEE an alert arrive instead of taking
it on faith. It is deliberately a plain Flask app with
no telemetry of its own: the pager is the thing that
tells you the observability stack works, so it stays
outside the stack it watches.

Alertmanager's webhook body is one JSON object with an
"alerts" list; each alert carries its labels, its
annotations, and its status (firing or resolved).
"""
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask("parcelpost-pager")

ALERTS = []


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "parcelpost-pager"})


@app.get("/")
def index():
    rows = ""
    for alert in reversed(ALERTS[-100:]):
        labels = alert["payload"].get("labels", {})
        annotations = alert["payload"].get("annotations", {})
        rows += (
            f"<tr><td>{alert['received_at']}</td>"
            f"<td>{alert['payload'].get('status', '?')}</td>"
            f"<td>{labels.get('alertname', '?')}</td>"
            f"<td>{labels.get('severity', '?')}</td>"
            f"<td>{annotations.get('summary', '')}</td></tr>\n"
        )
    return (
        "<html><head><title>Pager</title></head><body>"
        "<h1>Pager — alerts received</h1>"
        "<p>Alertmanager posts every firing and resolved alert here.</p>"
        "<table border='1'><tr><th>Received</th><th>Status</th>"
        "<th>Alert</th><th>Severity</th><th>Summary</th></tr>"
        f"{rows}</table></body></html>"
    )


@app.post("/alerts")
def receive_alerts():
    data = request.get_json(force=True, silent=True) or {}
    received_at = datetime.now(timezone.utc).isoformat()
    for alert in data.get("alerts", []):
        ALERTS.append({"received_at": received_at, "payload": alert})
    return jsonify({"received": len(data.get("alerts", []))})


@app.get("/alerts")
def list_alerts():
    return jsonify(ALERTS[-100:])


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8081")),
        threaded=True,
    )
