#!/usr/bin/env bash
# load-gen.sh — steady traffic against ParcelPost so
# there is always something to observe.
#
# Usage: bash tools/load-gen.sh [seconds] [requests-per-second]
#
# Each round does one parcel creation and one track, so
# every round is a full three-service trace. The default
# is 60 seconds at 2 rounds per second — about 240
# requests, enough for every rate() window in the labs.
# Run it in the background while you work in Grafana:
#   bash tools/load-gen.sh 300 2 &
set -euo pipefail

DURATION="${1:-60}"
RATE="${2:-2}"
DESTINATIONS=("Austin" "Chicago" "Denver" "Miami" "Seattle")
INTERVAL=$(awk -v r="$RATE" 'BEGIN { print 1 / r }')
END=$(( $(date +%s) + DURATION ))
i=0

echo "Load generator: ${DURATION}s at ~${RATE} rounds/second against http://127.0.0.1:8000"
while [ "$(date +%s)" -lt "$END" ]; do
  dest=${DESTINATIONS[$((i % ${#DESTINATIONS[@]}))]}
  weight=$((i % 5 + 1))
  curl -fsS -X POST http://127.0.0.1:8000/parcels \
    -H 'Content-Type: application/json' \
    -d "{\"destination\": \"$dest\", \"weight_kg\": $weight}" -o /dev/null || true
  curl -fsS "http://127.0.0.1:8000/parcels/PP-1001" -o /dev/null || true
  i=$((i + 1))
  sleep "$INTERVAL"
done
echo "Load generator done: $i rounds ($((i * 2)) requests)."
