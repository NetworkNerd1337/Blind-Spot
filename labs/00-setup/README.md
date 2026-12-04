# Lab 00 — Setup

## Goal

Get the whole observability stack running on your laptop
and prove every part of it answers, before any lab
depends on it.

## What you need

- Docker and Docker Compose (Docker Desktop, or Docker
  Engine on Linux).
- About 8 GB of free RAM. The stack is eleven
  containers; Grafana and Prometheus are the hungry
  ones.
- Ports 3000, 3100, 3200, 8000–8002, 8081, 9090, and
  9093 free on 127.0.0.1. Everything binds to
  localhost only — nothing in this stack is reachable
  from the rest of your network.

## 1. Start the stack

From the repository root:

```bash
docker compose up -d --build
```

The first start builds the four ParcelPost images and
pulls the rest. Give it a minute or two. Then prove it
works:

```bash
bash tools/check-env.sh
```

You want ten PASS lines. If anything says FAIL, read
what it is: the check names the service that did not
answer. The usual cause on a first start is impatience
— wait thirty seconds and run it again. If a container
keeps failing, `docker compose logs <service>` is the
next thing to read.

## 2. Log into Grafana

Open http://127.0.0.1:3000 and log in as `admin` /
`admin`. (Lab default. Change it if you ever expose
this stack beyond your laptop — which you should not.)

Grafana is the single pane of glass for the whole
series. Prometheus, Loki, and Tempo are all configured
as datasources already; you will not add one by hand
until a lab asks you to, and then only because the
lesson is the adding.

Check the datasources are there: **Connections →
Data sources**. You should see Prometheus (marked
default), Loki, and Tempo.

## 3. See the app

ParcelPost is a small parcel-tracking service — three
Flask services behind one user-facing API:

```bash
curl -s http://127.0.0.1:8000/ | python3 -m json.tool
curl -s http://127.0.0.1:8000/parcels/PP-1001 | python3 -m json.tool
```

The first parcel is already in the seed data. Create
one of your own:

```bash
curl -s -X POST http://127.0.0.1:8000/parcels \
  -H 'Content-Type: application/json' \
  -d '{"destination": "Denver", "weight_kg": 3}' | python3 -m json.tool
```

That one request is a three-service trace: `web` asks
`rates` for a quote and `labels` to print a label.
Lab 05 will show you the trace. For now, just notice
that it worked.

## 4. Make some traffic

An observability stack with no traffic is an empty
dashboard. Start the load generator in the background
and leave it running while you work:

```bash
bash tools/load-gen.sh 300 2 &
```

That is 300 seconds at about 2 rounds per second —
each round creates a parcel and tracks one. You will
restart it whenever a lab needs fresh data; the labs
say so when it matters.

## 5. Your first query

In Grafana, go to **Explore**, pick the Prometheus
datasource, and run:

```promql
up
```

Every target should read `1`. If a target reads `0`,
Prometheus cannot scrape it — check the target is
actually running (`docker compose ps`) before assuming
the query is wrong.

Then run:

```promql
sum(rate(http_requests_total{job="parcelpost-web"}[1m]))
```

That is the request rate of the web service. It should
be a small positive number while the load generator
runs. Lab 01 explains every part of that query.

## Check your work

- [ ] `bash tools/check-env.sh` prints 10 PASS lines.
- [ ] Grafana at http://127.0.0.1:3000 logs in as admin/admin.
- [ ] Connections → Data sources shows Prometheus, Loki, and Tempo.
- [ ] `curl http://127.0.0.1:8000/parcels/PP-1001` returns a parcel.
- [ ] `up` in Explore shows every target at 1.
- [ ] The request-rate query returns a number above zero while the load generator runs.

Next: [Lab 01 — Metrics & PromQL](../01-metrics-promql/README.md)
