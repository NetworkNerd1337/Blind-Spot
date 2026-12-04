# Contributing

This series is a teaching repo. Contributions that
make the labs clearer, more correct, or more honest
are welcome; contributions that make them cleverer are
not.

## What to fix

- A command that does not work as written.
- A version pin that has gone stale.
- An explanation that is wrong, or that a beginner
  cannot follow.
- A drill that passes when it should fail (or the
  reverse).

## What not to change

- Do not add a service to the stack without a lab
  that needs it. Every container earns its place.
- Do not add a paid service. The series is $0.
- Do not make a lab reading-only. If the learner is
  not running a command against the live stack, it is
  not a lab.

## How to contribute

1. Open an issue describing the problem, with the
   lab and the step number.
2. Or open a pull request against `main`. Keep it
   small: one lab, one fix.
3. Check your change the way CI does: `pytest`,
   `shellcheck`, `docker compose config -q`, and the
   lab itself, run by hand against the live stack.

## Style

- Short sentences. One idea per paragraph.
- Commands first, explanation after — the learner
  should be able to run the lab by reading the
  commands alone.
- Every claim about what a command prints should be
  something you watched it print.
- No placeholders. If a value is an example, say so
  and say what a real one looks like.

Next: [Roadmap](Roadmap)
