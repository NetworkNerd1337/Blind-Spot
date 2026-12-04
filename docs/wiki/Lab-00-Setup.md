# Lab 00 — Setup

Start the stack, prove every part of it answers, log
into Grafana, and run your first query.

## Steps

1. `docker compose up -d --build` from the repo root.
2. `bash tools/check-env.sh` — ten PASS lines.
3. Log into Grafana at http://127.0.0.1:3000 as
   `admin` / `admin`. Check Connections → Data sources:
   Prometheus (default), Loki, Tempo.
4. Prove the app works:
   `curl http://127.0.0.1:8000/parcels/PP-1001`, and
   create a parcel with a POST to `/parcels`.
5. Start the load generator in the background:
   `bash tools/load-gen.sh 300 2 &`
6. In Grafana Explore, run `up` against Prometheus —
   every target should read `1` — then run
   `sum(rate(http_requests_total{job="parcelpost-web"}[1m]))`
   and watch the request rate.

Full steps, with the exact commands and the checklist,
are in [labs/00-setup/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/00-setup/README.md).

## What can go wrong

- **A check fails in check-env.sh.** Read which one.
  The usual cause on a first start is impatience —
  wait thirty seconds and run it again.
- **A port is already in use.** Something else owns
  3000, 9090, or one of the app ports. Stop it or
  change the published port in `docker-compose.yml`.
- **The stack starts but Grafana shows no data.**
  The load generator is not running. Observability
  with no traffic is an empty dashboard.

Next: [Lab 01 — Metrics & PromQL](Lab-01-Metrics-and-PromQL)
