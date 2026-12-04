"""Structure checks for the lab tree: every lab has a README
with a Check-your-work list, every script has a shebang and
passes bash -n, every config parses, the Compose file
names the whole stack, the dashboard JSON is valid, the
alert rules name real metrics, and the tree is clean of
placeholders and attribution."""
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LABS = sorted((ROOT / "labs").iterdir())
FORBIDDEN = ["TODO", "FIXME", "XXX", "lorem ipsum"]
# Assembled from parts so this file itself does not contain the
# literal strings it is checking for.
ATTRIBUTION = ["Built by " + "Muse", "Co-authored-by", "Muse"]


def _compose():
    return yaml.safe_load((ROOT / "docker-compose.yml").read_text())


def _published_ports():
    ports = set()
    for service in _compose()["services"].values():
        for mapping in service.get("ports", []):
            host = str(mapping).split(":")[1]
            ports.add(int(host))
    return ports


def test_every_lab_has_a_readme_with_check_your_work():
    for lab in LABS:
        readme = lab / "README.md"
        assert readme.is_file(), f"{lab.name} has no README.md"
        assert "Check your work" in readme.read_text(), (
            f"{lab.name}/README.md has no 'Check your work' section"
        )


def test_shell_scripts_have_shebangs_and_parse():
    scripts = [p for p in ROOT.rglob("*.sh") if ".git" not in p.parts]
    assert scripts, "no shell scripts found"
    for script in scripts:
        first = script.read_text().splitlines()[0]
        assert first.startswith("#!"), f"{script} has no shebang"
        result = subprocess.run(
            ["bash", "-n", str(script)], capture_output=True, text=True
        )
        assert result.returncode == 0, (
            f"bash -n failed for {script}: {result.stderr}"
        )


def test_python_compiles():
    files = [
        p
        for p in ROOT.rglob("*.py")
        if ".git" not in p.parts and "tests" not in p.parts
    ]
    assert files, "no Python files found"
    for path in files:
        # In-memory compile on purpose: `python -m py_compile`
        # writes a .pyc into the tree, and this repo must
        # stay free of __pycache__.
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


def test_telemetry_module_imports_and_serves():
    # The riskiest imports in the tree are the OTel ones
    # (the log exporter lives in a private module path).
    # Prove the shared module imports and a service
    # answers /health, /metrics, and /faults without a
    # stack — the OTLP endpoint is a closed port here,
    # so exports fail fast and silently in the
    # background instead of hanging the test.
    import os

    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://127.0.0.1:9"
    sys.path.insert(0, str(ROOT / "services"))
    from common.telemetry import create_service, shutdown_telemetry

    app, _logger = create_service("parcelpost-test")
    client = app.test_client()
    assert client.get("/health").status_code == 200
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert b"http_requests_total" in metrics.data
    assert client.get("/faults").status_code == 200
    resp = client.post("/faults", json={"latency_ms": 0, "error_rate": 0})
    assert resp.status_code == 200
    assert resp.get_json()["latency_ms"] == 0
    shutdown_telemetry()


def test_compose_file_names_the_whole_stack():
    compose = _compose()
    services = compose["services"]
    for name in (
        "grafana", "prometheus", "loki", "tempo", "otel-collector",
        "alertmanager", "pager", "web", "rates", "labels", "node-exporter",
    ):
        assert name in services, f"compose is missing service {name}"
    assert "grafana:13.3.2" in services["grafana"]["image"]
    assert "prometheus:v3.16.0" in services["prometheus"]["image"]
    assert "loki:3.7.11" in services["loki"]["image"]
    assert "tempo:3.1.1" in services["tempo"]["image"]
    assert "opentelemetry-collector-contrib:0.166.0" in services["otel-collector"]["image"]
    assert "alertmanager:v0.35.1" in services["alertmanager"]["image"]
    assert "node-exporter:v1.13.1" in services["node-exporter"]["image"]
    # The app services are built from one Dockerfile;
    # the command picks which service runs.
    for name, module in (
        ("web", "web.app"),
        ("rates", "rates.app"),
        ("labels", "labels.app"),
        ("pager", "pager.app"),
    ):
        assert services[name]["command"] == ["python", "-m", module], (
            f"{name} does not run {module}"
        )
    # Every published port binds localhost only.
    for service in services.values():
        for mapping in service.get("ports", []):
            assert str(mapping).startswith("127.0.0.1:"), (
                f"published port is not localhost-only: {mapping}"
            )


def test_prometheus_config_references_real_services():
    config = yaml.safe_load(
        (ROOT / "observability" / "prometheus" / "prometheus.yml").read_text()
    )
    services = set(_compose()["services"])
    for job in config["scrape_configs"]:
        for static in job["static_configs"]:
            for target in static["targets"]:
                host = target.split(":")[0]
                assert host in services or host == "localhost", (
                    f"scrape target {target} is not a compose service"
                )
    assert config["alerting"]["alertmanagers"][0]["static_configs"][0][
        "targets"
    ] == ["alertmanager:9093"]
    rules = list((ROOT / "observability" / "prometheus" / "rules").glob("*.yml"))
    assert len(rules) == 2, f"expected 2 rule files, found {len(rules)}"


def test_alert_rules_name_real_metrics_and_alerts():
    alerts = yaml.safe_load(
        (ROOT / "observability" / "prometheus" / "rules" / "alerts.yml").read_text()
    )
    names = [r["alert"] for r in alerts["groups"][0]["rules"]]
    for expected in (
        "ParcelPostHighErrorRate",
        "ParcelPostHighLatency",
        "ParcelPostInstanceDown",
    ):
        assert expected in names, f"alert rule {expected} is missing"
    for rule in alerts["groups"][0]["rules"]:
        assert (
            "http_requests_total" in rule["expr"]
            or "http_request_duration_seconds" in rule["expr"]
            or "up{" in rule["expr"]
        ), f"{rule['alert']} references no known metric"
        assert "for" in rule, f"{rule['alert']} has no for: duration"
    slo = yaml.safe_load(
        (ROOT / "observability" / "prometheus" / "rules" / "slo.yml").read_text()
    )
    slo_rules = slo["groups"][0]["rules"]
    records = [r["record"] for r in slo_rules if "record" in r]
    assert "slo:parcelpost_track_availability:ratio_rate5m" in records
    assert "slo:parcelpost_track_latency_p95:5m" in records
    slo_alerts = [r["alert"] for r in slo_rules if "alert" in r]
    assert "ParcelPostErrorBudgetFastBurn" in slo_alerts
    assert "ParcelPostErrorBudgetSlowBurn" in slo_alerts


def test_otel_collector_pipelines_are_wired():
    config = yaml.safe_load(
        (
            ROOT / "observability" / "otel-collector" / "otel-collector.yaml"
        ).read_text()
    )
    pipelines = config["service"]["pipelines"]
    assert pipelines["traces"]["exporters"] == ["otlp/tempo"]
    assert pipelines["logs"]["exporters"] == ["otlphttp/loki"]
    assert "tempo:4317" in config["exporters"]["otlp/tempo"]["endpoint"]
    assert "loki:3100/otlp" in config["exporters"]["otlphttp/loki"]["endpoint"]


def test_grafana_datasources_link_the_pillars():
    datasources = yaml.safe_load(
        (
            ROOT
            / "observability"
            / "grafana"
            / "provisioning"
            / "datasources"
            / "datasources.yaml"
        ).read_text()
    )["datasources"]
    by_uid = {d["uid"]: d for d in datasources}
    assert set(by_uid) == {"prometheus", "loki", "tempo"}
    assert by_uid["prometheus"]["isDefault"] is True
    assert by_uid["tempo"]["jsonData"]["tracesToLogsV2"]["datasourceUid"] == "loki"
    derived = by_uid["loki"]["jsonData"]["derivedFields"]
    assert derived[0]["datasourceUid"] == "tempo"
    assert "trace_id" in derived[0]["matcherRegex"]


def test_dashboard_json_is_valid_and_uses_real_metrics():
    dashboard = json.loads(
        (ROOT / "labs" / "02-dashboards" / "parcelpost-golden-signals.json").read_text()
    )
    assert dashboard["title"] == "ParcelPost — Golden Signals"
    assert len(dashboard["panels"]) == 6, (
        f"expected 6 panels, found {len(dashboard['panels'])}"
    )
    known_metrics = {
        "http_requests_total",
        "http_request_duration_seconds_bucket",
        "http_requests_in_flight",
        "process_cpu_seconds_total",
        "node_memory_MemAvailable_bytes",
        "node_memory_MemTotal_bytes",
    }
    for panel in dashboard["panels"]:
        assert panel["targets"], f"panel {panel['title']} has no targets"
        for target in panel["targets"]:
            expr = target["expr"]
            assert any(m in expr for m in known_metrics), (
                f"panel {panel['title']} queries no known metric: {expr}"
            )


def test_error_rate_queries_default_to_zero_on_a_healthy_stack():
    # Regression test for the first CI failure (Lab 02
    # drill): on a healthy stack there are no 5xx series
    # at all, and a missing series is not zero — the
    # Error rate panel showed No data instead of 0, and
    # the availability recording rules produced no
    # samples at all. Any query that divides a 5xx rate
    # by a total must default the numerator with
    # `or vector(0)` — except alert rules, where an
    # empty expression correctly means "stay quiet".
    dashboard = json.loads(
        (ROOT / "labs" / "02-dashboards" / "parcelpost-golden-signals.json").read_text()
    )
    error_panel = next(
        p for p in dashboard["panels"] if p["title"] == "Error rate"
    )
    assert "or vector(0)" in error_panel["targets"][0]["expr"], (
        "Error rate panel has no or vector(0) default"
    )
    slo = yaml.safe_load(
        (ROOT / "observability" / "prometheus" / "rules" / "slo.yml").read_text()
    )
    records = [r for g in slo["groups"] for r in g["rules"] if "record" in r]
    availability = [
        r for r in records if "availability" in r["record"]
    ]
    assert len(availability) == 2
    for rule in availability:
        assert "or vector(0)" in rule["expr"], (
            f"recording rule {rule['record']} has no or vector(0) default"
        )


def test_tempo_config_has_no_removed_blocks():
    # Tempo 3.x removed the ingester and compactor
    # blocks. A 2.x config copied onto the 3.1 image
    # refuses to start — CI would only find that out
    # after minutes of a dead container.
    text = (ROOT / "observability" / "tempo" / "tempo.yaml").read_text()
    assert not re.search(r"^ingester:", text, re.MULTILINE)
    assert not re.search(r"^compactor:", text, re.MULTILINE)
    assert "backend: local" in text
    assert "4317" in text


def test_ci_python_one_liners_have_no_embedded_newlines():
    # Regression test for the Lab 03 CI failure: a
    # multi-line `python3 -c '...'` inside a YAML block
    # scalar keeps the continuation lines' indentation,
    # and Python -c chokes on the leading whitespace
    # (IndentationError: unexpected indent). Every -c
    # program in ci.yml must be a single line, like the
    # Lab 01 drill's. The Lab 02 drill's heredoc is the
    # only exception — it is a `python3 -` stdin
    # program, not -c, so it is not matched here.
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    for match in re.finditer(r"python3 -c '([^']*)'", text):
        program = match.group(1)
        assert "\n" not in program, (
            f"multi-line python3 -c program in ci.yml: {program[:80]!r}"
        )


def test_lab05_drill_hunts_for_a_creation_trace():
    # Regression test for the Lab 05 CI failure: the
    # drill took traces[0] from the Tempo search, and
    # half the traffic is single-span reads — the first
    # trace was a read with one span, so the "three or
    # more spans" assertion failed. The drill must loop
    # over the returned trace IDs and accept only one
    # with the manual quote-and-label span.
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    lab05 = text.split("Lab 05 drill")[1].split("Lab 06 drill")[0]
    assert 't[0]["traceID"]' not in lab05
    assert "quote-and-label" in lab05
    assert "limit=20" in lab05


def test_capstone_drill_waits_for_the_baseline_to_settle():
    # Regression test for the capstone CI failure: the
    # drill ran verify.sh on the healthy stack half a
    # second after Lab 04 cleared its fault, while the
    # 1-minute rate window and the firing alert still
    # held the broken period — so the baseline check
    # failed on a stack that was already fixed. The
    # drill must poll verify.sh until it passes before
    # breaking anything.
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    capstone = text.split("Capstone drill")[1].split("break-it.sh")[0]
    assert "if bash labs/capstone/verify.sh; then" in capstone
    assert "seq 1 120" in capstone
    assert 'test "$SETTLED" = "1"' in capstone


def test_capstone_drill_waits_for_the_broken_state_too():
    # Mirror of the baseline bug, found by the next CI
    # run: the drill ran verify.sh the instant after
    # break-it.sh, while the 1-minute windows were still
    # full of clean traffic — so verify passed on a
    # broken stack. The drill must poll until verify.sh
    # fails before asserting it does, and the load
    # generator must still be running that late in the
    # run (900s, not 600s).
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    capstone = text.split("Capstone drill")[1].split("fix-it.sh")[0]
    assert "if ! bash labs/capstone/verify.sh; then" in capstone
    assert 'test "$BROKEN" = "1"' in capstone
    assert "load-gen.sh 900 2" in text


def test_lab_docs_reference_only_published_ports():
    # Every 127.0.0.1:PORT in a lab README or wiki page
    # must be a port the compose file actually
    # publishes — otherwise the learner curls a port
    # nothing listens on.
    published = _published_ports()
    port_re = re.compile(r"127\.0\.0\.1:(\d+)")
    bad = []
    for path in list((ROOT / "labs").rglob("*.md")) + list(
        (ROOT / "docs" / "wiki").glob("*.md")
    ):
        for match in port_re.finditer(path.read_text()):
            if int(match.group(1)) not in published:
                bad.append(f"{path.relative_to(ROOT)}: port {match.group(1)}")
    assert not bad, f"references to unpublished ports: {bad}"


def test_no_placeholders_or_attribution():
    bad = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix in {".pyc"} or "tests" in path.parts:
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        for needle in FORBIDDEN + ATTRIBUTION:
            if needle in text:
                bad.append(f"{path}: {needle}")
    assert not bad, f"forbidden strings found: {bad}"
