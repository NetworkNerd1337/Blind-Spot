"""ParcelPost rates — shipping-rate quotes.

Pure arithmetic, no state: a quote is a base fee plus
weight plus a destination surcharge. The point of this
service is not the math — it is the second span in the
trace, and the service whose absence (or slowness)
shows up downstream in web's errors.
"""
import os

from flask import jsonify, request

from common.telemetry import create_service, log_event

app, logger = create_service("parcelpost-rates")

SURCHARGE = {
    "Austin": 0,
    "Chicago": 2,
    "Denver": 3,
    "Miami": 4,
    "Seattle": 5,
}


@app.get("/")
def index():
    return jsonify(
        {
            "service": "parcelpost-rates",
            "endpoints": {"quote": "POST /quote {destination, weight_kg}"},
        }
    )


@app.post("/quote")
def quote():
    data = request.get_json(force=True, silent=True) or {}
    destination = data.get("destination", "Austin")
    weight_kg = float(data.get("weight_kg", 1))
    price = 5.00 + 1.20 * weight_kg + SURCHARGE.get(destination, 6)
    eta_days = 2 + int(weight_kg) % 3
    log_event(
        logger, "INFO", "quote.calculated",
        destination=destination, weight_kg=weight_kg, price_usd=round(price, 2),
    )
    return jsonify(
        {
            "destination": destination,
            "weight_kg": weight_kg,
            "price_usd": round(price, 2),
            "currency": "USD",
            "eta_days": eta_days,
        }
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8001")),
        threaded=True,
    )
