# CoreBase DevFlow

**Repository-native AI software engineering harness — documented development/pilot candidate.**

New tasks require all six delivery stages, current artifact reviews, and passing checks over declared inputs. Existing tasks keep their legacy policy. Requirement coverage reports are advisory.

DevFlow combines **16 AI engineering skill packages**, local context compilation, task lifecycle checks, traceability, source-scoped approvals, verification evidence, and project knowledge. The harness supplements an AI coding host; it does not replace that host's model/runtime or security controls.

## Start here

- [Complete expected target repository structure](<engineer-docs/workflows/Expected Target Repository Structure.md>)

- [Product purpose and boundaries](engineer-docs/product/product-overview.md)
- [Architecture and components](engineer-docs/architecture/architecture-overview.md)
- [Strict runtime workflow](engineer-docs/guides/runtime-workflow.md)
- [Primary development workflows](engineer-docs/workflows/three-primary-workflows.md)
- [Skill catalogue (16 skills)](engineer-docs/guides/skill-catalogue.md)
- [Getting started](engineer-docs/guides/getting-started.md)
- [Subsystem technical designs](engineer-docs/design/subsystem-designs.md)
- [Documentation navigation](engineer-docs/README.md)
- [Validation evidence](engineer-docs/release-operations/release-evidence.md)
- [Release readiness](engineer-docs/release-operations/release-readiness.md)

## Install into another repository

From inside the target repository, install the complete kit. The host root defaults to `.agents`; set it to another repository directory when needed:

```bash
bash /absolute/path/to/devflow/install.sh
# Use --host .gemini to install under another host root.
```

Installation **does** initialize a safe, non-destructive engineering workspace and bundle the Python runtime under `.devflow/devflow-runtime/` by default. Use `--dry-run` to preview or `--no-init` to skip scaffolding. The launcher is `.devflow/devflow`; state and manifests also live under `.devflow/`. See [Installation and adoption](engineer-docs/guides/installation.md) for upgrades, multiple hosts and removal.

## Quick verification

Requires Python 3.9+. Python 3.9 syntax compatibility is checked; execution on an actual 3.9 interpreter requires separate validation.

```bash
python -m unittest discover -s tests -q
python -m specharness demo --root /tmp/spec-harness-demo
```

The demonstration intentionally contains blocked checks; it does not produce a production-approved feature. Use `python -m specharness <action> --help` and [CLI reference](engineer-docs/guides/cli-reference.md).

## Layout

- `skills/`: sixteen skills with `SKILL.md`, `references/`, and owned templates.
- `specharness/`: local Python implementation and CLI.
- `shared/`: cross-skill standards. Each artifact template is owned by one skill under `skills/<skill>/templates/`.
- `engineer-docs/`: canonical engineering documentation (product, requirements, architecture, design, workflows, guides, quality, release-operations).

## Readiness

The distribution includes executable unit and integration contracts. See the validation evidence for observed results. **Unattended production use is NOT certified**: check execution is not sandboxed; review identities are unverified; real host adapters, CI attestations and resilience gates are incomplete. Controlled pilot only, with independent code review and CI.
