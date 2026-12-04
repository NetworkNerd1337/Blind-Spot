#!/usr/bin/env bash
# fix-it.sh — clear all four capstone faults and restore
# the alert threshold break-it.sh changed.
#
# Usage: bash labs/capstone/fix-it.sh
#
# After this, wait two to three minutes for the rate
# windows to slide past the broken period, then run
# verify.sh — it should pass.
set -euo pipefail

cd "$(dirname "$0")/../.." || exit 1

curl -fsS -X POST http://127.0.0.1:8002/faults \
  -H 'Content-Type: application/json' \
  -d '{"latency_ms": 0, "degraded": false}' >/dev/null
echo "Labels faults cleared."

curl -fsS -X POST http://127.0.0.1:8000/faults \
  -H 'Content-Type: application/json' \
  -d '{"cpu_burn": false, "error_rate": 0}' >/dev/null
echo "Web faults cleared."

RULES="observability/prometheus/rules/alerts.yml"
if grep -q ") > 0.99$" "$RULES"; then
  sed -i 's/) > 0.99$/) > 0.1/' "$RULES"
  curl -fsS -X POST http://127.0.0.1:9090/-/reload >/dev/null
  echo "Alert threshold restored to 0.1 and Prometheus reloaded."
else
  echo "Alert threshold was already 0.1 — nothing to restore."
fi

echo "Faults cleared. Wait two to three minutes, then run bash labs/capstone/verify.sh."
