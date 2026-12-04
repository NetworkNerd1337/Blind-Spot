# Blind Spot

A learning lab for teaching observability — metrics,
logs, and traces — by running a real stack on your
laptop, breaking a real app on purpose, and finding
the break with evidence instead of guesses.

> Your dashboard says everything is fine. Your users
> disagree. This series teaches you to find out who is
> right — and to build the kind of observability that
> would have told you first. You run the stack. You
> break the app. You prove what is wrong with a query,
> a log line, or a trace.

[![Labs](https://img.shields.io/badge/labs-8-brightgreen)](https://github.com/NetworkNerd1337/Blind-Spot)
[![Cost](https://img.shields.io/badge/cost-%240-blue)](https://github.com/NetworkNerd1337/Blind-Spot)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![CI](https://github.com/NetworkNerd1337/Blind-Spot/actions/workflows/ci.yml/badge.svg)](https://github.com/NetworkNerd1337/Blind-Spot/actions/workflows/ci.yml)

## Who this is for

Novice to intermediate learners. You have used a
dashboard, and you have probably been paged by an
alert you did not understand at least once. No prior
observability experience is assumed — Lab 01 starts
from "what is a metric?" and the capstone expects you
to have done the labs in order.

## The reference stack

One Docker Compose stack for the whole series: the
Grafana LGTM stack — Grafana 13, Prometheus 3.16,
Loki 3.7, Tempo 3.1, the OpenTelemetry Collector,
Alertmanager — plus ParcelPost, a three-service
parcel-tracking demo app (web, rates, labels) that
emits metrics, structured logs, and traces, and breaks
on purpose through a `/faults` endpoint on each
service.

Why Compose and not Kubernetes: the point of this
series is observability, not orchestration. A
container is the honest shape of a service, and the
whole stack starts in seconds with one command.

Metrics are scraped by Prometheus directly from each
service's `/metrics` endpoint. Traces and logs flow
through the collector over OTLP. Each piece has exactly
one owner — that split is itself a teaching point.

## The labs

| Lab | Title | What you learn |
| --- | --- | --- |
| [00](labs/00-setup) | Setup | Docker, Compose, proving the stack works |
| [01](labs/01-metrics-promql) | Metrics & PromQL | Counters, gauges, histograms; PromQL |
| [02](labs/02-dashboards) | Dashboards | Golden signals, variables, dashboard as code |
| [03](labs/03-logs) | Logs | LogQL, structured logs, trace IDs, cardinality |
| [04](labs/04-alerts) | Alerts | Alert rules, Alertmanager, the pager, silences |
| [05](labs/05-traces) | Traces | OpenTelemetry, Tempo, finding the slow span |
| [06](labs/06-slos-error-budgets) | SLOs & Error Budgets | SLIs, burn-rate alerts, the cost lesson |
| [Capstone](labs/capstone) | Everything's Green, Users Are Angry | Four faults, three pillars, one incident report |

## Quick start

```bash
docker compose up -d --build
bash tools/check-env.sh
```

Then open Grafana at http://127.0.0.1:3000 (admin /
admin) and start Lab 00.

## The series

Blind Spot is part of a series of hands-on labs, all
with the same formula: one reference environment, eight
functional labs, a self-publishing wiki. See the
[wiki Home](https://github.com/NetworkNerd1337/Blind-Spot/wiki/Home)
for the full lab list and reading order.
