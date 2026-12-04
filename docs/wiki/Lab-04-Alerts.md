# Lab 04 — Alerts

Make the stack tell you when something is wrong — for
real, not as a theory.

## The ideas

- **Alert on symptoms, not causes.** "Error rate
  above 10%" points at the logs; "something is wrong"
  points nowhere.
- **`for:` is the difference between an alert and a
  flapping graph.** A one-second blip should not wake
  anyone.
- **A silence is not a fix.** It is a promise that
  someone is handling it — and it expires.
- **The dead-man's switch.** Rules that need traffic
  cannot fire when traffic stops. `absent()` catches
  the service that goes completely quiet.
- **Would you get woken for it?** If the answer is no,
  it is not a page — it is a ticket, or a dashboard
  panel, or nothing.

## The flow

Prometheus evaluates the rule → Alertmanager receives
the firing alert → the webhook receiver posts it to
the pager at http://127.0.0.1:8081/. Three hops, each
one visible. The lab fires ParcelPostHighErrorRate
with a real fault, watches it go pending → firing →
pager, silences it, fixes the cause, and adds the
`absent()` rule of its own.

Full steps and the checklist are in
[labs/04-alerts/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/04-alerts/README.md).

Next: [Lab 05 — Traces](Lab-05-Traces)
