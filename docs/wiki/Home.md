# Blind Spot

A learning lab for teaching observability — metrics,
logs, and traces — by running a real stack on your
laptop, breaking a real app on purpose, and finding
the break with evidence instead of guesses.

[![Labs](https://img.shields.io/badge/labs-8-brightgreen)](https://github.com/NetworkNerd1337/Blind-Spot)
[![Cost](https://img.shields.io/badge/cost-%240-blue)](https://github.com/NetworkNerd1337/Blind-Spot)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/LICENSE)
[![CI](https://github.com/NetworkNerd1337/Blind-Spot/actions/workflows/ci.yml/badge.svg)](https://github.com/NetworkNerd1337/Blind-Spot/actions/workflows/ci.yml)

## Pick a path

| If you… | Start here |
| --- | --- |
| Have never run an observability stack | [Lab 00 — Setup](Lab-00-Setup), then go in order |
| Can query Prometheus but have never traced a request | [Lab 05 — Traces](Lab-05-Traces) |
| Want to see the whole stack at once | [The Reference Network](The-Reference-Network) |
| Are stuck on something | [Troubleshooting](Troubleshooting) |
| Want the terms defined | [Glossary](Glossary) |

## The labs

| Lab | Title | What you will do |
| --- | --- | --- |
| 00 | [Setup](Lab-00-Setup) | Start the stack, prove it works, run your first query |
| 01 | [Metrics & PromQL](Lab-01-Metrics-and-PromQL) | Read counters, gauges, and histograms; write PromQL |
| 02 | [Dashboards](Lab-02-Dashboards) | Build the golden-signals dashboard, as code |
| 03 | [Logs](Lab-03-Logs) | LogQL, structured logs, trace IDs, cardinality |
| 04 | [Alerts](Lab-04-Alerts) | Fire a real alert, watch it reach the pager, silence it |
| 05 | [Traces](Lab-05-Traces) | Follow a request across three services, find the slow span |
| 06 | [SLOs & Error Budgets](Lab-06-SLOs-and-Error-Budgets) | Turn a promise into a number and a burn-rate alert |
| Capstone | [Everything's Green, Users Are Angry](Capstone) | Four faults at once — diagnose, fix, prove, write it up |

## The reference stack

One Docker Compose stack for the whole series: the
Grafana LGTM stack — Grafana, Prometheus, Loki, Tempo,
the OpenTelemetry Collector, Alertmanager — plus
ParcelPost, a three-service parcel-tracking demo app
that emits metrics, logs, and traces, and breaks on
purpose.

## Current state

| Item | State |
| --- | --- |
| Labs | 8 (00–06 + capstone) |
| Reference stack | Grafana 13 + Prometheus 3.16 + Loki 3.7 + Tempo 3.1, Docker Compose |
| Cost | $0 — everything runs on your laptop |
| License | Apache 2.0 |

## Where this wiki comes from

These pages live in the repository under `docs/wiki/` and are published here automatically on every push to `main`. To change a page, edit the file in the repo and open a pull request — never edit pages directly in the wiki editor, because the next publish overwrites them.

See [Maintaining This Wiki](Maintaining-This-Wiki).

## Why this is free and not for sale

The whole series is $0 and runs on a laptop. Grafana, Prometheus, Loki, Tempo, and OpenTelemetry are free, and there is nothing to buy. The labs are here to teach, not to sell.

Next: [The Reference Network](The-Reference-Network)
