#!/usr/bin/env bash
# check-env.sh — prove the Blind Spot stack is up and
# answering before you start a lab.
#
# Usage: bash tools/check-env.sh
#
# Ten checks. Every one prints PASS or FAIL, and the
# script exits non-zero if any check fails. Run it after
# `docker compose up -d` and whenever a lab tells you
# something "should be working" and you want proof.
set -uo pipefail

cd "$(dirname "$0")/.." || exit 1

PASS=0
FAIL=0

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

check "docker is installed" command -v docker
check "docker compose is installed" docker compose version

check "stack containers are running" bash -c '
  test "$(docker compose ps --format "{{.State}}" | grep -vc running)" = "0"'

check "grafana answers" curl -fsS --max-time 5 http://127.0.0.1:3000/api/health
check "prometheus is ready" curl -fsS --max-time 5 http://127.0.0.1:9090/-/ready
check "loki is ready" curl -fsS --max-time 5 http://127.0.0.1:3100/ready
check "tempo is ready" curl -fsS --max-time 5 http://127.0.0.1:3200/ready
check "alertmanager is ready" curl -fsS --max-time 5 http://127.0.0.1:9093/-/ready
check "parcelpost services answer" bash -c '
  curl -fsS --max-time 5 http://127.0.0.1:8000/health >/dev/null &&
  curl -fsS --max-time 5 http://127.0.0.1:8001/health >/dev/null &&
  curl -fsS --max-time 5 http://127.0.0.1:8002/health >/dev/null'
check "pager answers" curl -fsS --max-time 5 http://127.0.0.1:8081/health

echo
echo "$PASS passed, $FAIL failed."
test "$FAIL" = "0"
