# Reproducible local pilot — 26 October 2026

This is a **harness-level integration pilot**, not a complete real AI-assisted feature delivery. The fixture creates a task and one registered required source, demonstrates a blocked gate before testing, runs a local Python assertion, accepts the task based on verified local evidence, modifies its required source and observes `BLOCKED` and `CONTEXT_INCOMPLETE`.

Results are in `pilot-results.json`, captured from the CLI in an isolated temporary root. Run `python -m specharness benchmark` for the independent included smoke fixture.

## Acceptance boundaries

- Demonstrated: required-context readiness, missing-evidence block, executed check, local evidence acceptance, stale-source block.
- Not demonstrated: AI-generated specification quality, real code delivery, authenticated human approval, production CI, hostile command isolation, real host integration or entire milestone acceptance.

Do not use this fixture as proof of production readiness.
