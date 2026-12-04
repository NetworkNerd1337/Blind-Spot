#!/usr/bin/env bash
# verify.sh — prove the stack is healthy, fault by fault.
#
# Usage: bash labs/capstone/verify.sh
#
# Exits 0 only if all four checks pass. Each check
# names the symptom it looks for and the pillar it
# reads, so a failure tells you where to look next.
# Needs the load generator running — with no traffic
# there is nothing to measure, and the checks say so.
set -uo pipefail

PASS=0
FAIL=0

prom_query() {
  # $1 = PromQL. Prints the first result value, or
  # nothing if the query returns no series.
  curl -fsS --max-time 10 -G http://127.0.0.1:9090/api/v1/query \
    --data-urlencode "query=$1" | python3 -c '
import json, sys
d = json.load(sys.stdin)
r = d.get("data", {}).get("result", [])
print(r[0]["value"][1] if r else "")
'
}

below() {
  # below <value> <threshold>: exit 0 if value is a
  # number and below the threshold.
  python3 -c "import sys; v = '$1'; sys.exit(0 if v != '' and float(v) < $2 else 1)"
}

check() {
  local name="$1"
  shift
  if "$@" >/dev/null 2>&1; then
    echo "PASS: $name"
    PASS=$((PASS + 1))
  else
    echo "FAIL: $name"
    FAIL=$((FAIL + 1))
  fi
}

# 1. Labels latency: p95 under 1s. (Traces would name
# the slow span; this is the metric version of it.)
P95=$(prom_query 'histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{job="parcelpost-labels"}[1m])))')
check "labels p95 latency under 1s (got ${P95:-no data})" below "$P95" 1

# 2. No ERROR log lines from labels in the last minute.
END=$(date +%s)000000000
START=$(( $(date +%s) - 60 ))000000000
ERRORS=$(curl -fsS --max-time 10 -G "http://127.0.0.1:3100/loki/api/v1/query_range" \
  --data-urlencode 'query={service_name="parcelpost-labels"} |= "ERROR"' \
  --data-urlencode "start=$START" --data-urlencode "end=$END" \
  --data-urlencode "limit=10" | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(sum(len(r.get("values", [])) for r in d.get("data", {}).get("result", [])))
')
check "no ERROR log lines from labels in the last minute (got $ERRORS)" test "$ERRORS" = "0"

# 3. Web process CPU under half a core.
CPU=$(prom_query 'rate(process_cpu_seconds_total{job="parcelpost-web"}[1m])')
check "web process CPU under 0.5 cores (got ${CPU:-no data})" below "$CPU" 0.5

# 4. Web error ratio under 10% AND the high-error-rate
# alert not firing. Both halves matter: a low ratio
# with a firing alert means the alert is stale, and a
# high ratio with a silent alert is the blind spot
# itself — the dashboard red, nobody paged.
RATIO=$(prom_query 'sum(rate(http_requests_total{job="parcelpost-web",status=~"5.."}[1m])) / sum(rate(http_requests_total{job="parcelpost-web"}[1m]))')
FIRING=$(curl -fsS --max-time 10 http://127.0.0.1:9090/api/v1/alerts | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(sum(1 for a in d.get("data", {}).get("alerts", [])
          if a.get("labels", {}).get("alertname") == "ParcelPostHighErrorRate"
          and a.get("state") == "firing"))
')
check_alert_consistent() {
  below "$RATIO" 0.1 && test "$FIRING" = "0"
}
check "web error ratio under 10% and alert silent (ratio ${RATIO:-no data}, firing $FIRING)" check_alert_consistent

echo
echo "$PASS passed, $FAIL failed."
test "$FAIL" = "0"
