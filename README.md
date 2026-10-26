# AI Software Engineering Delivery Kit

**Independent AI software engineering harness — integrated source distribution.**

AI Software Engineering Delivery Kit combines 16 skill packages with task-aware context compilation, project-local lifecycle state, requirement traceability, evidence checks and persistent knowledge. This is our own architecture, not a fork or compatibility layer for the earlier reference repository.

## Components
- `skills/`: sixteen `specharness-*` skill packages with `SKILL.md`, `references/`, `templates/`, `examples/`.
- `specharness/`: Python implementation of context, workflow, traceability, local check execution, knowledge, and skill installation.
- `shared/`: common governance, identity, artifact and handoff standards.
- `templates/`: reusable project-level engineering artifacts.
- `docs/`: product scope, architecture, contracts, SDLC roadmap and supported commands.
- `tests/`: automated contract, behavior and assurance tests.
- `examples/`: illustrative project material.

## Quickstart

Requires Python 3.11+. From the unpacked repository:

```bash
python -m unittest discover -s tests -v
python -m specharness skills
python -m specharness benchmark
python -m specharness demo --root /tmp/corebase-demo
python -m specharness compile --root /tmp/corebase-demo --task M04-S01 --skill specharness-specify
```

Read `docs/INDEPENDENT_ARCHITECTURE.md`, `docs/PRODUCT_SCOPE.md`, and `docs/M0_TO_M10_PLAN.md` before extending the platform.

## Safety and maturity

This is a **fully packaged standalone development candidate**, not a certified production release. Local checks execute trusted commands and are not sandboxed. Review identities are self-declared. Host adapters are plans, not tested integrations. Significant M8–M10 acceptance work remains. Do not treat recorded provenance as a cryptographic CI attestation.
