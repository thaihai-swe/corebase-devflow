# CoreBase DevFlow

**Repository-native AI software engineering harness — documented development/pilot candidate.**

DevFlow combines **16 AI engineering skill packages**, local context compilation, task lifecycle checks, traceability, source-scoped approvals, verification evidence, and project knowledge. The harness supplements an AI coding host; it does not replace that host's model/runtime or security controls.

## Start here

- [Product purpose and boundaries](docs/01-product/product-overview.md)
- [Architecture and components](docs/03-architecture/architecture-overview.md)
- [End-to-end engineering workflow](docs/05-workflows/end-to-end-sdlc.md)
- [Getting started](docs/06-guides/getting-started.md)
- [Source-aligned technical designs](docs/04-design/README.md)
- [Documentation navigation](docs/README.md)
- [Validation evidence](docs/07-quality/validation-report.md)
- [Release readiness](docs/08-release-operations/release-readiness.md)

## Install into another repository

Preview and install all 16 skills plus their shared references for a supported coding host:

```bash
./install.sh --target ../universal-agent-harness --host codex --dry-run
./install.sh --target ../universal-agent-harness --host codex --apply
./install.sh --target ../universal-agent-harness --host codex --validate
```

Installation does **not** automatically initialize the target repository or install the Python runtime. See [Installation and adoption](docs/06-guides/installation.md) for upgrades, `--init`, multi-host setup, and removal.

## Quick verification

Requires Python 3.11+ (validated in this environment with Python 3.13).

```bash
python -m unittest discover -s tests -q
python -m specharness skills
python -m specharness benchmark
python -m specharness demo --root /tmp/spec-harness-demo
```

The demonstration intentionally contains blocked checks; it does not produce a production-approved feature. Use `python -m specharness <action> --help` and [CLI reference](docs/06-guides/cli-reference.md).

## Layout

- `skills/`: sixteen skills, each with `SKILL.md`, `references/`, `templates/`, `examples/`.
- `specharness/`: local Python implementation and CLI.
- `shared/` and `templates/`: intended cross-skill standards and reusable artifacts.
- `docs/01..08/`: canonical documentation; older drafts under `docs/reference-legacy/`.

## Readiness

36 recovered regression tests and local smoke test passed, but **unattended production use is NOT certified**: check execution is not sandboxed; review identities are unverified; real host adapters, CI attestations and resilience gates are incomplete. Controlled pilot only, with independent code review and CI.

