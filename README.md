# CoreBase DevFlow

**Repository-native AI software engineering harness — documented development/pilot candidate.**

DevFlow combines **16 AI engineering skill packages**, local context compilation, task lifecycle checks, traceability, source-scoped approvals, verification evidence, and project knowledge. The harness supplements an AI coding host; it does not replace that host's model/runtime or security controls.

## Start here

- [Complete expected target repository structure](Expected%20Target%20Repository%20Structure.md)

- [Product purpose and boundaries](engineer-docs/01-product/product-overview.md)
- [Architecture and components](engineer-docs/03-architecture/architecture-overview.md)
- [End-to-end engineering workflow](engineer-docs/05-workflows/end-to-end-sdlc.md)
- [Getting started](engineer-docs/06-guides/getting-started.md)
- [Source-aligned technical designs](engineer-docs/04-design/README.md)
- [Documentation navigation](engineer-docs/README.md)
- [Validation evidence](engineer-docs/07-quality/validation-report.md)
- [Release readiness](engineer-docs/08-release-operations/release-readiness.md)

## Install into another repository

From inside the target repository, install the complete kit. Only `--host` is required; defaults are `--target . --apply --init`:

```bash
bash /absolute/path/to/devflow/install.sh --host codex
./.devflow/devflow doctor --root .
```

Installation **does** initialize a safe, non-destructive engineering workspace and bundle the Python runtime under `.devflow/devflow-runtime/` by default. Use `--dry-run` to preview or `--no-init` to skip scaffolding. The launcher is `.devflow/devflow`; state and manifests also live under `.devflow/`. See [Installation and adoption](engineer-docs/06-guides/installation.md) for upgrades, multiple hosts and removal.

## Quick verification

Requires Python 3.9+. Python 3.9 syntax compatibility is checked; execution on an actual 3.9 interpreter requires separate validation.

```bash
python -m unittest discover -s tests -q
python -m specharness skills
python -m specharness benchmark
python -m specharness demo --root /tmp/spec-harness-demo
```

The demonstration intentionally contains blocked checks; it does not produce a production-approved feature. Use `python -m specharness <action> --help` and [CLI reference](engineer-docs/06-guides/cli-reference.md).

## Layout

- `skills/`: sixteen skills, each with `SKILL.md`, `references/`, `templates/`, `examples/`.
- `specharness/`: local Python implementation and CLI.
- `shared/`: cross-skill standards. Each artifact template is owned by one skill under `skills/<skill>/templates/`.
- `docs/01..08/`: canonical documentation; older drafts under `docs/reference-legacy/`.

## Readiness

Earlier validation reports describe 36 regression tests and a local smoke test (test source files are not present in this distribution), but **unattended production use is NOT certified**: check execution is not sandboxed; review identities are unverified; real host adapters, CI attestations and resilience gates are incomplete. Controlled pilot only, with independent code review and CI.
