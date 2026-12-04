# Roadmap

Ideas for where Blind Spot could go next. None of
these are promised; they are recorded here so good
ideas do not get lost.

## Near term

- **A second demo app that speaks gRPC.** The traces
  would cross a different protocol, and the
  instrumentation story changes with it.
- **Log-based metrics in Loki.** Derive a metric from
  log lines (error counts by service) and alert on it
  — the bridge between Lab 03 and Lab 04.
- **Grafana OnCall / incident workflow.** The pager is
  a webhook receiver; a real on-call rotation is the
  next step up.

## Longer term

- **Profiling with Pyroscope.** The fourth pillar:
  continuous profiling would show *where* the CPU
  burn in the capstone actually goes.
- **Multi-window burn-rate alerts at production
  windows.** Lab 06 compresses the windows to 5m/30m
  so they fire in a session; a follow-up lab could run
  the stack for a day and use the real 1h/6h windows.
- **Black-box probing.** A prober that checks the app
  from the outside (the way users see it) and an
  alert on probe failure — the missing complement to
  all the white-box telemetry in this series.

## Deliberately not on the roadmap

- **Kubernetes.** The CrashLoopBackOff series owns
  Kubernetes. This series stays on Compose so the
  focus stays on observability.
- **A paid SaaS backend.** The series is $0 and
  self-hosted by design.
- **Mimir.** Single-node Prometheus is the right scale
  for a laptop lab.

Next: [Maintaining This Wiki](Maintaining-This-Wiki)
