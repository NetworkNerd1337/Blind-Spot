# Troubleshooting

## The stack will not start

- `docker compose ps` — which container is not
  running? `docker compose logs <service>` is the
  next thing to read.
- **A port is already in use.** Something else owns
  3000, 9090, or one of the app ports. Stop it, or
  change the published port in `docker-compose.yml`.
- **The build fails on pip install.** The services
  need network access to PyPI at build time. Check
  the error: a proxy or an offline laptop is the
  usual cause.

## check-env.sh reports a FAIL

- Read which check. It names the service that did
  not answer.
- **First start:** wait thirty seconds and run it
  again. Grafana and Tempo are the slowest to become
  ready.
- **A ParcelPost service fails:** `docker compose logs web`
  (or rates, labels, pager). A Python traceback there
  names the problem.

## Grafana shows no data

- **The load generator is not running.** No traffic,
  no series. Start it: `bash tools/load-gen.sh 300 2 &`
- **Wrong datasource.** Explore defaults to
  Prometheus; a LogQL query needs the Loki datasource
  and a TraceQL query needs Tempo.
- **Wrong time range.** The default is the last hour.
  If the stack just started, the interesting data is
  in the last 5 minutes.

## Prometheus shows a target DOWN

- **ParcelPost target down:** the service crashed or
  its `/metrics` endpoint is broken. `curl
  http://127.0.0.1:8000/metrics` from the host tells
  you which.
- **A fault is on.** The error-rate fault never
  touches `/metrics`, but check anyway:
  `curl http://127.0.0.1:8000/faults`.

## An alert will not fire

- **The condition is not true.** Check the query on
  Status → Rules — Prometheus shows the current value.
- **It is pending, not firing.** The `for:` duration
  has not elapsed yet. Wait it out.
- **The threshold was changed.** The capstone does
  this on purpose. Read the rule file.

## A trace is missing spans

- **The downstream service was not called.** A fault
  that fails a request in `web` before the handler
  runs produces no downstream spans. That is correct
  behaviour, not missing data.
- **The collector is down.** Spans go app →
  collector → Tempo. If the collector is not running,
  nothing arrives. `docker compose logs otel-collector`.

## The pager is empty

- **No alert is firing.** The pager only lists what
  Alertmanager sent it. Check Prometheus Status →
  Rules first.
- **Alertmanager cannot reach the pager.** The webhook
  URL is `http://pager:8081/alerts` — inside the
  compose network. `docker compose logs alertmanager`
  shows delivery errors.

## How to start over

```bash
docker compose down -v
docker compose up -d --build
bash tools/check-env.sh
```

That throws away all data — metrics, logs, traces,
dashboards you built by hand — and starts clean. The
repo files are never touched.

Next: [Contributing](Contributing)
