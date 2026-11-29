# CoreBase DevFlow

CoreBase DevFlow combines an **AI Software Engineering Harness**, a **Project Documentation and Template Kit**, and a **Context Engineering Harness**. Sixteen manually invoked skills serve as the sole user interface—running a **zero-dependency Python 3.9+ stdlib runtime** internally for lean JSON contracts, reusable templates, bounded context assembly, and canonical JSON task ledgers so end-users never type CLI commands. The host supplies the model, context window, file tools, and execution permissions; the adopter repository owns code, documents, and evidence.

Install in an existing project:

```bash
bash /absolute/path/to/corebase-devflow/install.sh --target /path/to/project
```

- [Quickstart](QUICKSTART.md) — installation, diagnostics, and your first skill.
- [Onboarding guide](docs/guides/onboarding.md) — skill-first walkthrough of all 16 skills.
- [Workflow playbook](docs/guides/workflows.md) — feature, bug-fix, greenfield, brownfield, milestone, and recovery flows.
- [Documentation index](docs/README.md) — guides, reference, and diagrams.
- [Maintainer guide](docs/specs/README.md) — specifications and contract checks.

## Artifact-first work, canonical JSON task ledger & boundaries

- Standalone work lives under `artifacts/work/{work-id-and-name}/` (`FEAT-001`, `BUG-001`, `EN-001`) without requiring milestones.
- Structured task plans use `implementation-tasks.json` (schema v2) with deterministic updates, `task approve --actor --note`, `task authorize`, `task next`, `task graph`, `task check --run`, and `task verify --from-report`.
- Kit `docs/` are never copied into adopter repos; `--init` scaffolds 9 `NOT_STARTED` project starters (7 under `docs/` + 2 under `.corebase-devflow/config/`) plus `AGENTS.md` and preserves all existing user files.
- Boundaries: DevFlow does not enforce host permissions, auto-invoke skills, manage host context windows, or grant human approval. Structural `PASS` (`exit 0`) is never a production or semantic certification.
