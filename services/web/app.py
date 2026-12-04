"""ParcelPost web — the user-facing service.

Creates parcels, tracks them, and gets quotes. Every
parcel creation is a three-service trace: web calls
rates for a quote and labels to print a label, inside
one manual span called "quote-and-label", so Lab 05 has
a span to point at that is not auto-generated.

Parcel IDs are PP-1004 and up; the seed file provides
PP-1001 to PP-1003, and the labels service seeds the
matching labels.
"""
import json
import os

import requests
from flask import jsonify, request
from opentelemetry import trace

from common.telemetry import FAULTS, create_service, log_event

app, logger = create_service("parcelpost-web")

RATES_URL = os.environ.get("RATES_URL", "http://rates:8001")
LABELS_URL = os.environ.get("LABELS_URL", "http://labels:8002")
NEXT_PARCEL = 1004

with open(os.path.join(os.path.dirname(__file__), "..", "seed.json")) as f:
    PARCELS = {p["parcel_id"]: dict(p) for p in json.load(f)["parcels"]}

TRACER = trace.get_tracer("parcelpost.web")


@app.get("/")
def index():
    return jsonify(
        {
            "service": "parcelpost-web",
            "endpoints": {
                "create parcel": "POST /parcels {destination, weight_kg}",
                "track parcel": "GET /parcels/<parcel_id>",
                "list parcels": "GET /parcels",
                "get a quote": "GET /quote?destination=X&weight_kg=Y",
            },
        }
    )


@app.post("/parcels")
def create_parcel():
    global NEXT_PARCEL
    data = request.get_json(force=True, silent=True) or {}
    destination = data.get("destination", "Austin")
    weight_kg = data.get("weight_kg", 1)
    parcel_id = f"PP-{NEXT_PARCEL}"
    NEXT_PARCEL += 1

    # One manual span around both downstream calls, so
    # the trace shows the fan-out as a single named
    # unit of work instead of two unrelated spans.
    with TRACER.start_as_current_span("quote-and-label") as span:
        span.set_attribute("parcel.destination", destination)
        span.set_attribute("parcel.weight_kg", weight_kg)
        quote = requests.post(
            RATES_URL + "/quote",
            json={"destination": destination, "weight_kg": weight_kg},
            timeout=5,
        )
        label = requests.post(
            LABELS_URL + "/labels", json={"parcel_id": parcel_id}, timeout=5
        )

    if quote.status_code != 200:
        log_event(logger, "ERROR", "parcel.quote_failed", parcel_id=parcel_id)
        return jsonify({"error": "rates service failed"}), 502
    if label.status_code not in (200, 201):
        log_event(logger, "ERROR", "parcel.label_failed", parcel_id=parcel_id)
        return jsonify({"error": "labels service failed"}), 502

    parcel = {
        "parcel_id": parcel_id,
        "destination": destination,
        "weight_kg": weight_kg,
        "status": "in_transit",
        "price_usd": quote.json()["price_usd"],
        "label_id": label.json()["label_id"],
    }
    PARCELS[parcel_id] = parcel
    log_event(
        logger, "INFO", "parcel.created",
        parcel_id=parcel_id, destination=destination,
        price_usd=parcel["price_usd"],
    )
    return jsonify(parcel), 201


@app.get("/parcels")
def list_parcels():
    return jsonify(sorted(PARCELS.values(), key=lambda p: p["parcel_id"]))


@app.get("/parcels/<parcel_id>")
def track_parcel(parcel_id):
    parcel = PARCELS.get(parcel_id)
    if parcel is None:
        log_event(logger, "WARNING", "parcel.not_found", parcel_id=parcel_id)
        return jsonify({"error": f"no parcel {parcel_id}"}), 404
    # Track crosses a service boundary on purpose: the
    # label status lives in the labels service, so even
    # a read is a two-service trace.
    label_status = "unknown"
    try:
        resp = requests.get(
            LABELS_URL + "/labels/" + parcel["label_id"], timeout=5
        )
        if resp.status_code == 200:
            label_status = resp.json()["status"]
    except requests.RequestException:
        log_event(
            logger, "WARNING", "parcel.label_lookup_failed",
            parcel_id=parcel_id,
        )
    result = dict(parcel)
    result["label_status"] = label_status
    return jsonify(result)


@app.get("/quote")
def get_quote():
    destination = request.args.get("destination", "Austin")
    weight_kg = request.args.get("weight_kg", 1, type=float)
    resp = requests.post(
        RATES_URL + "/quote",
        json={"destination": destination, "weight_kg": weight_kg},
        timeout=5,
    )
    return jsonify(resp.json()), resp.status_code


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
        threaded=True,
    )
