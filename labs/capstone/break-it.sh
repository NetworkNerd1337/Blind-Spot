#!/usr/bin/env bash
# break-it.sh — break the stack four ways at once.
#
# Usage: bash labs/capstone/break-it.sh
#
# Four faults, each visible in exactly one place:
#   1. Labels takes 2s per request — traces + latency.
#   2. Labels printer jammed — ERROR logs only, still 200s.
#   3. Web burns a whole CPU core — saturation.
#   4. Half of web requests fail — but the alert
#      threshold is raised so high it never fires.
# Run verify.sh afterwards: it should fail.
set -euo pipefail

cd "$(dirname "$0")/../.." || exit 1

echo "Fault 1: labels service takes 2s per request."
curl -fsS -X POST http://127.0.0.1:8002/faults \
  -H 'Content-Type: application/json' \
  -d '{"latency_ms": 2000}' >/dev/null

echo "Fault 2: labels printer jammed (ERROR logs, still 200s)."
curl -fsS -X POST http://127.0.0.1:8002/faults \
  -H 'Content-Type: application/json' \
  -d '{"degraded": true}' >/dev/null

echo "Fault 3: web service burns a whole CPU core."
curl -fsS -X POST http://127.0.0.1:8000/faults \
  -H 'Content-Type: application/json' \
  -d '{"cpu_burn": true}' >/dev/null

echo "Fault 4: half of web requests fail — and the alert threshold is raised."
curl -fsS -X POST http://127.0.0.1:8000/faults \
  -H 'Content-Type: application/json' \
  -d '{"error_rate": 0.5}' >/dev/null

RULES="observability/prometheus/rules/alerts.yml"
if grep -q ") > 0.1$" "$RULES"; then
  sed -i 's/) > 0.1$/) > 0.99/' "$RULES"
  curl -fsS -X POST http://127.0.0.1:9090/-/reload >/dev/null
  echo "Alert threshold raised from 0.1 to 0.99 and Prometheus reloaded."
else
  echo "Alert threshold was not 0.1 — leaving it alone."
fi

echo "Stack is broken four ways. Run bash labs/capstone/verify.sh — it should fail."
