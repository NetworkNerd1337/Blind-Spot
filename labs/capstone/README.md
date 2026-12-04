# Capstone — Everything's Green, Users Are Angry

## The scenario

It is a Tuesday morning. The ParcelPost support channel
is filling up: parcels are slow to create, some labels
come back wrong, the site feels sluggish. And your
dashboard — the golden-signals dashboard you built in
Lab 02 — says everything is fine.

It is not fine. Four things are broken at once, and
each one is visible in exactly one place. Your job:
find all four, fix all four, and prove the stack is
healthy again — with evidence, not with "it looks
better now".

Start the load generator first, and leave it running:
`bash tools/load-gen.sh 600 2 &`

Take a baseline first: `bash labs/capstone/verify.sh`
should pass all four checks. If you just came from
Lab 04, give it a minute — the 1-minute rate window
still holds the broken period for a little while
after the fault clears, and the alert takes a moment
to go quiet.

## 1. Break it

```bash
bash labs/capstone/break-it.sh
```

Four faults, applied at once:

1. **The labels service takes 2 seconds per request.**
2. **The labels printer is jammed** — labels still
   come back, but degraded, and something is wrong in
   the logs.
3. **The web service is burning a whole CPU core.**
4. **Half of all web requests are failing** — and the
   alert that should page you has been quietly
   neutered.

## 2. Prove it is broken

```bash
bash labs/capstone/verify.sh
```

It should fail, and it should tell you which checks
failed. That list is your incident: four symptoms to
explain. Do not fix anything yet — diagnose first.

Give it a minute first: the faults take a moment to
show up in the 1-minute windows, so verify.sh can
pass in the first seconds after break-it.sh. If it
passes, wait and run it again.

## 3. Diagnose, one pillar at a time

Work the pillars in the order that answers the
cheapest question first:

- **Metrics (Lab 01, Lab 02).** Open the golden
  signals dashboard. What is red, and what is green?
  The green panels are information too — they tell
  you where the problem is *not*. Check the web
  service's process CPU and the labels p95.
- **Logs (Lab 03).** Something is writing ERROR
  lines. Which service, and what do the lines say?
  Remember: a service can log errors and still
  return 200s. Metrics will never show you that.
- **Traces (Lab 05).** Pick a slow parcel creation
  and open its trace. Which span is eating the time?
  The span name is the diagnosis.
- **Alerts (Lab 04, Lab 06).** The pager is quiet.
  Is that because nothing is wrong — or because the
  alert cannot fire? Read the rule in
  `observability/prometheus/rules/alerts.yml` and
  compare the threshold with the error rate you can
  see in Prometheus. One of them has been changed.

Write down each fault, the evidence for it, and the
pillar that revealed it, as you go. The incident
report template is at `incident-report-template.md`
— fill it in as you diagnose, not afterwards from
memory.

## 4. Fix it

```bash
bash labs/capstone/fix-it.sh
```

That clears the faults and restores the alert
threshold. Then wait two to three minutes — the rate
windows need time to slide past the broken period —
and prove it:

```bash
bash labs/capstone/verify.sh
```

All four checks should pass. If one still fails, read
what it says: it names the symptom that is still
present, and the pillar that can still see it.

## 5. Write it up

Finish the incident report. A good one answers:

- What did users feel, and when?
- What was broken, fault by fault, with the evidence
  for each?
- Why did the dashboard say everything was green?
- What would have caught each fault sooner?

The last question is the point of the whole series.
A blind spot is not a missing dashboard — it is a
signal you never collected, an alert that cannot fire,
or a log nobody reads. Name yours.

## Check your work

- [ ] `verify.sh` failed on the broken stack, with four failed checks.
- [ ] You can name all four faults and the pillar that revealed each one.
- [ ] You found the changed alert threshold and can say what it was changed to.
- [ ] After `fix-it.sh` and a few minutes, `verify.sh` passes all four checks.
- [ ] The incident report is filled in — not from memory, from the evidence you collected.
- [ ] `git status` is clean: `fix-it.sh` restored the alert threshold it changed.
