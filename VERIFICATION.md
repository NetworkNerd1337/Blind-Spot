# Verification

How this series was checked before it was published,
and what is still only proven by CI. Nothing here is
claimed that was not actually run.

## Verified live on this machine

- **pytest: 16 passed, 0 failed** (`PYTHONDONTWRITEBYTECODE=1
  python -m pytest tests/ -q -p no:cacheprovider` in a
  fresh venv, root + services requirements installed).
  The suite covers: lab structure, wiki links resolve,
  the Next chain closes, shell shebangs and `bash -n`,
  `py_compile`, compose stack and image pins,
  localhost-only published ports, Prometheus config /
  service cross-check, alert and SLO rule checks,
  collector pipeline wiring, Grafana datasource pillar
  links, dashboard JSON validity with real-metric
  expressions, the Tempo no-ingester/no-compactor
  regression test, and no placeholders or attribution.
- **Live smoke test of all four services** (rates,
  labels, web, pager) run with the venv Python against
  real HTTP on 127.0.0.1, OTLP endpoint pointed at a
  closed port: `POST /quote` → 200 with a price;
  `POST /labels` → 201; `POST /parcels` → 201 with the
  full parcel (price from rates, label from labels);
  `GET /parcels/PP-1001` → 200 with `label_status`
  "printed" (the two-service read works); `GET
  /parcels` lists the 3 seed parcels plus the new one;
  `GET /quote` proxies to rates; `/metrics` exposes
  `http_requests_total` and
  `http_request_duration_seconds_*`; `/faults` accepts
  and clears `error_rate`; with `error_rate` 1.0 a
  parcel creation fails with the deliberate injected
  500; structured JSON log lines carry `trace_id` and
  `span_id`; the pager accepts a webhook POST and lists
  it. **This smoke test caught a real bug** — see
  "Bugs found and fixed".
- **ShellCheck clean** (`--severity=warning`) on all
  8 shell scripts; **bash -n clean** on the same.
- **All 11 YAML files parse** (compose, Prometheus,
  Loki, Tempo, collector, alertmanager, Grafana
  provisioning, both rule files, both workflows),
  including `.github` explicitly.
- **`docker compose config -q` passes.**
- **py_compile clean** on all Python files.
- **Version pins verified live** before writing them
  in (Docker Hub API for images, PyPI for Python
  packages): Grafana **13.3.2**, Prometheus **v3.16.0**,
  Loki **3.7.11**, Tempo **3.1.1**, OTel Collector
  Contrib **0.166.0**, Alertmanager **v0.35.1**,
  node-exporter **v1.13.1**, Flask **3.1.3**,
  prometheus_client **0.26.0**, opentelemetry-sdk/api/
  exporter-otlp-proto-http **1.45.3**,
  opentelemetry-instrumentation-flask/requests/logging
  **0.66b3**, requests **2.34.2**, actions/checkout
  v7.0.1, setup-python v7.1.0, pytest 9.2.0, PyYAML
  6.0.4.
- **Cross-checked by reading:** every port, hostname,
  and file path between the compose file, the service
  configs, the lab READMEs, and the wiki pages. All
  published ports are 127.0.0.1-only; every
  `127.0.0.1:<port>` referenced in labs/wiki/CI is a
  port compose publishes; every inter-service hostname
  (`rates`, `labels`, `otel-collector`, `prometheus`,
  `loki`, `tempo`, `pager`) is a compose service name.
  The SLO and alert expressions use the handler label
  `"/parcels/<parcel_id>"`, which is the Flask route
  template `telemetry.py` records — not the raw path —
  so cardinality stays bounded and the expressions
  match real series.

## Verified by reading / config validation only

- The Prometheus, Loki, Tempo, collector, and
  Alertmanager configs were read against the projects'
  own documentation (notably the Tempo 3.x removal of
  the `ingester` and `compactor` blocks — the config
  uses the 3.x live-store + backend scheduler shape,
  and a regression test forbids the removed blocks).
  They were not run against the real binaries here.
- The Grafana datasource provisioning (including the
  derived-field regex that turns a log line's
  `trace_id` into a link to Tempo) was validated by
  reading the YAML and the dashboard JSON, not by
  opening Grafana.
- The CI drills were read line by line against the
  live service APIs they call (Prometheus `/api/v1/query`
  and `/api/v1/rules`, Loki `query_range`, Tempo
  `/api/search` and `/api/traces/<id>`, the pager
  `/alerts`, the Grafana dashboard import API). The
  readiness waits poll; there is no fixed sleep before
  a drill.

## NOT verified here — CI carries it

- **`docker compose up` was never run here.** This
  machine has no Docker daemon. The full stack coming
  up, the services finding each other by compose DNS,
  and every CI drill against the live stack are
  GitHub Actions' job. If CI is red, the series is not
  done.
- The Tempo `/api/search` response shape, the exact
  Loki label produced from the OTLP `service.name`
  resource attribute (`service_name`), and the
  Grafana dashboard import are all asserted by CI
  drills, not by anything run here.

## Bugs found and fixed

1. **Web expected 200 from labels; labels returns
   201.** `POST /labels` correctly returns 201
   (creation), but `web/app.py` treated any status
   other than 200 as a failure — so every parcel
   creation failed with "labels service failed" even
   though the label had printed. Found by the live
   smoke test. Fixed: web accepts 200 or 201.
2. **Deprecated `LoggingHandler`.** The OTLP log
   handler imported from `opentelemetry.sdk._logs` is
   deprecated in SDK 1.45.3 (pytest showed the
   DeprecationWarning). The current handler lives in
   `opentelemetry.instrumentation.logging.handler`.
   Fixed the import and added the
   `opentelemetry-instrumentation-logging==0.66b3` pin.
3. **CI YAML broke on multi-line `python3 -c`
   strings.** Several drills had the continuation
   lines of a single-quoted Python snippet at column
   0, which terminates the `run: |` block scalar and
   makes YAML fail with "could not find expected ':'".
   Fixed by indenting the continuation lines into the
   block — but that fix itself broke the drills a
   second way (see 9): the indented lines reached
   Python with leading whitespace. (The `python3 -
   <<'EOF'` heredoc in the Lab 02 drill is fine —
   YAML dedents the block, so `EOF` reaches bash at
   column 0.)
4. **Test asserted too narrow a metric name.** The
   alert-rules test only accepted `http_requests_total`
   or `up{`, but the latency rule uses
   `http_request_duration_seconds_bucket`. Fixed the
   assertion.
5. **Test process waited ~14s on OTLP retries.** The
   telemetry smoke test pointed the exporters at a
   closed port; on exit the SDK's background threads
   retried with backoff. Added `shutdown_telemetry()`
   and a call in the test; the suite now takes ~10s.
6. **ShellCheck SC2164.** `cd` without `|| exit` in
   `tools/check-env.sh` and both capstone scripts.
   Fixed in all three.
7. **Capstone `verify.sh` called a shell function
   from a child shell.** Check 4 originally ran
   `bash -c` invoking the `below` function, which is
   invisible to a child shell. Fixed with a proper
   `check_alert_consistent` function in the same shell.
8. **Error-rate queries returned no data on a healthy
   stack (found by CI, Lab 02 drill).** Prometheus has
   no zero for a series that does not exist: with zero
   5xx responses, the `status=~"5.."` selector matches
   nothing, so the Error rate panel showed No data
   instead of 0 and the drill's assertion failed. Fixed
   with `or vector(0)` on the numerator, in the
   dashboard JSON and in both availability recording
   rules in `slo.yml` — those had the same latent bug
   and would have failed the Lab 06 drill (an SLI that
   produces no samples on a healthy stack). The alert
   rule in `alerts.yml` is intentionally unchanged: an
   alert whose expression matches nothing stays quiet,
   which is what you want. Lab 01 now teaches the
   mechanism and Lab 02 names the fix; a repo test pins
   it in both places.
9. **Multi-line `python3 -c` snippets failed with
   IndentationError (found by CI, Lab 03 drill).** The
   fix for bug 3 indented the continuation lines of
   five `-c` programs, and YAML passed them through
   with their leading whitespace intact — so Python
   saw `    import json, sys` as the first line and
   died immediately. The drill never even reached
   Loki. Fixed by rewriting all five programs as
   single-line `-c` strings (semicolons and
   comprehensions instead of loops), matching the Lab
   01 drill's form, and verifying each one locally
   against sample JSON before pushing. A repo test now
   fails the build if any `python3 -c` program in
   ci.yml contains a newline.
10. **Lab 05 drill took the first trace in the list
    (found by CI).** Half the traffic is single-span
    reads, so `traces[0]` was a coin flip — it came up
    a `GET /parcels/<parcel_id>` read with exactly one
    span, and the "three or more spans" assertion
    failed. The drill now searches 20 traces and
    accepts the first one with three or more spans
    including the manual `quote-and-label` span, which
    is what a learner does when they open traces until
    they find a creation. The Lab 05 README had the
    same latent flaw ("open one") and now tells the
    learner a single-span trace was a read and to open
    another. A repo test pins the drill's selection
    logic.
11. **Capstone drill asserted the healthy baseline
    half a second after Lab 04 cleared its fault
    (found by CI).** The fault was genuinely cleared,
    but the 1-minute rate window and the firing alert
    still held the broken period — verify.sh measured
    a 97% error ratio and a firing alert on a stack
    that was already fixed. The drill now polls
    verify.sh until the baseline passes (up to four
    minutes) before breaking anything, the same way it
    already polled after fix-it.sh. The capstone README
    now tells the learner to take a baseline first and
    to give it a minute if they just came from Lab 04.
    A repo test pins the poll.
12. **Capstone drill asserted the broken state the
    instant after break-it.sh (found by CI).** The
    mirror image of bug 11: the 1-minute windows were
    still full of clean traffic, so verify.sh passed
    all four checks on a stack that had just been
    broken four ways. The drill now polls until
    verify.sh actually fails before asserting it does.
    The CI load generator was also extended from 600s
    to 900s — with the new polls the capstone can run
    past the old 10-minute window, and verify.sh needs
    live traffic to measure anything. The capstone
    README now tells the learner the same thing: if
    verify.sh passes right after break-it.sh, wait and
    run it again. A repo test pins the poll.

## Version pins that changed from the plan

- Grafana 13.3 → **13.3.2** (13.3.2 is the latest
  13.3 patch; the plan's 13.3 does not exist as a
  Docker tag).
- Loki 3.7 → **3.7.11** (same reason).
- Tempo 3.1 → **3.1.1** (same reason).
- Added **opentelemetry-instrumentation-logging
  0.66b3** (bug 2 above).
- Everything else matched the plan as written.
