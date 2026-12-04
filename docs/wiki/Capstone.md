# Capstone — Everything's Green, Users Are Angry

A Tuesday morning. Support is filling up: parcels are
slow to create, some labels come back wrong, the site
feels sluggish. And the golden-signals dashboard says
everything is fine.

It is not fine. Four things are broken at once, and
each one is visible in exactly one place.

## The faults

1. **Labels takes 2 seconds per request** — visible
   in traces and latency.
2. **The labels printer is jammed** — ERROR logs only,
   still 200s. No metric moves.
3. **Web burns a whole CPU core** — saturation.
4. **Half of web requests fail** — and the alert that
   should page you has been quietly neutered.

## The flow

```bash
bash labs/capstone/break-it.sh
bash labs/capstone/verify.sh    # should fail, four checks
# diagnose, one pillar at a time
bash labs/capstone/fix-it.sh
# wait two to three minutes for the rate windows to clear
bash labs/capstone/verify.sh    # should pass, four checks
```

Then write the incident report
(`labs/capstone/incident-report-template.md`) from the
evidence you collected — not from memory. The last
question in it is the point of the whole series: what
would have caught each fault sooner?

Full steps and the checklist are in
[labs/capstone/README.md](https://github.com/NetworkNerd1337/Blind-Spot/blob/main/labs/capstone/README.md).

Next: [Glossary](Glossary)
