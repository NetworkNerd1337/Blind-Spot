"""ParcelPost labels — label printing.

The third span in the trace, and the home of the
capstone's quietest fault. When the `degraded` fault is
set, the printer is "jammed": the service still answers
200, but the label comes back degraded and an ERROR
line goes to the logs. No metric moves. That is the
whole point — a failure no dashboard can see, which
only the logs can prove.
"""
import json
import os

from flask import jsonify, request

from common.telemetry import FAULTS, create_service, log_event

app, logger = create_service("parcelpost-labels")

NEXT_LABEL = 5004
LABELS = {
    "LBL-5001": {"label_id": "LBL-5001", "parcel_id": "PP-1001", "status": "printed"},
    "LBL-5002": {"label_id": "LBL-5002", "parcel_id": "PP-1002", "status": "printed"},
    "LBL-5003": {"label_id": "LBL-5003", "parcel_id": "PP-1003", "status": "printed"},
}


@app.get("/")
def index():
    return jsonify(
        {
            "service": "parcelpost-labels",
            "endpoints": {
                "print label": "POST /labels {parcel_id}",
                "get label": "GET /labels/<label_id>",
            },
        }
    )


@app.post("/labels")
def print_label():
    global NEXT_LABEL
    data = request.get_json(force=True, silent=True) or {}
    parcel_id = data.get("parcel_id", "PP-unknown")
    label_id = f"LBL-{NEXT_LABEL}"
    NEXT_LABEL += 1
    if FAULTS["degraded"]:
        # Still a 200. The caller cannot tell from the
        # status code that anything is wrong — only the
        # log line and the degraded status say so.
        log_event(
            logger, "ERROR", "label.printer_jammed",
            parcel_id=parcel_id, label_id=label_id,
        )
        label = {"label_id": label_id, "parcel_id": parcel_id, "status": "degraded"}
    else:
        log_event(
            logger, "INFO", "label.printed",
            parcel_id=parcel_id, label_id=label_id,
        )
        label = {"label_id": label_id, "parcel_id": parcel_id, "status": "printed"}
    LABELS[label_id] = label
    return jsonify(label), 201


@app.get("/labels/<label_id>")
def get_label(label_id):
    label = LABELS.get(label_id)
    if label is None:
        return jsonify({"error": f"no label {label_id}"}), 404
    return jsonify(label)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8002")),
        threaded=True,
    )
