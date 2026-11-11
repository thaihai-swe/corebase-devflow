# CoreBase DevFlow

CoreBase DevFlow is a **skills-first AI Software Engineering Harness**: sixteen host-consumed engineering skill bundles, shared artifact contracts, local installer and optional checks. It provides procedures, not a separate AI execution runtime. The host supplies model, context, file tools and execution permissions; the adopter repository owns code, documents and evidence.

## Install skills in an existing project

```bash
bash /absolute/path/to/corebase-devflow/install.sh --target /path/to/project
```

Defaults: Python 3.9+ for installer, `--host codex` (install root `.agents/`), `--apply`, and project foundation initialization. `--host claude` installs to `.claude/`. Use `--dry-run`, `--validate`, `--no-init`, or `--uninstall` as needed. Installation creates missing starter files and **never overwrites project documents**. Installed managed files are protected by a SHA-256 ownership manifest. Manual-only invocation is specified in every skill and its JSON contract. Each skill declares explicit manual invocation, including a `` frontmatter hint for compatible hosts. Actual host loading and policy enforcement must still be checked in each installed host.

## Choose an engineering workflow

- **New project:** `devflow-product-init` → `devflow-product-discover` → `devflow-product-define` → `devflow-architecture-design` → optional planning.
- **Known feature:** `devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.
- **Bug fix, architecture change, milestone or existing code:** select the shortest safe workflow using [skill selection](docs/06-user-guide/skill-selection.md). Verification and required approvals are never skipped.

Every stage requires a separate explicit user invocation (`$devflow-*` in Codex or `/devflow-*` in Claude Code). A broad end-to-end request does not authorize chaining. Skills can only suggest the next manual stage.

A useful first prompt: “Use `devflow-product-discover` to inspect this repository's existing code and project documents. State observed facts with source paths and revisions, open questions and blockers. Do not change code.”

## Documentation

All 16 skills include `references/contract.json` with required/conditional inputs, output ownership, context profiles and suggestion-only handoffs. See [skill design](docs/04-design/skill-system-design.md) and [context and knowledge design](docs/04-design/context-knowledge-design.md). Mandatory sources are resolved before optional exploration; conflicts and blockers are reported, and continuity is kept in project-owned artifacts.

[Documentation index](docs/README.md) · [Product](docs/01-product/product-overview.md) · [Requirements](docs/02-requirements/product-requirements.md) · [Architecture](docs/03-architecture/architecture-overview.md) · [Design](docs/04-design/skill-system-design.md) · [Workflows](docs/05-workflows/workflow-overview.md) · [Getting started](docs/06-user-guide/getting-started.md) · [Target project structure](docs/reference/target-project-structure.md)

Kit source `docs/` is **not** copied to adopter projects. A project receives independently owned `docs/` starter files, one empty `milestones/` directory for the unified milestone/feature workspaces. See [target project structure](docs/reference/target-project-structure.md).

## Maintainer checks

```bash
python3 tools/skill_quality_selftest.py
python3 tools/context_harness_selftest.py
python3 tools/runtime_harness_selftest.py
python3 tools/check_contracts.py
python3 tools/assess_quality.py
python3 tools/assess_quality.py --compare-context <fixture.json>
python3 tools/build_release.py --output /tmp/corebase-devflow.zip
```

The installer puts the 16 skills in `<host>/skills/`, and one shared, host-independent context harness under `.corebase-devflow/`. The central ownership manifest protects updates across multiple hosts. The executable launcher calls only allowlisted, read-only Python utilities; it never invokes skills. Run from the adopter project root:

```bash
./.corebase-devflow/bin/corebase-devflow --help
./.corebase-devflow/bin/corebase-devflow context symbol --file src/module.py --name function_name
./.corebase-devflow/bin/corebase-devflow validate artifacts --work-id FEAT-001
```

For the shorter command `corebase-devflow`, opt in to `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"` while in the project root; the installer does not change your shell settings. Optional provider tooling is described in [integrations](docs/06-user-guide/integrations.md).

## Boundaries

This kit does not enforce permissions, invoke skills automatically, sandbox commands, manage the host context window, store a context database or grant approval. Planned checks and documentation reviews are not executed test evidence. Structural test PASS is not a production-readiness certification. Actual host discovery and project outcomes remain externally dependent.

The project-local `corebase-devflow doctor` and `corebase-devflow assurance` commands provide read-only diagnostics, lifecycle, consistency, measurement and deterministic evaluation checks. They do not invoke skills or approve engineering outputs.

## Unified milestone features (vNext)

Default delivery hierarchy: **Project → Milestone → Feature → Implementation Tasks → Verification**. Installing the kit creates only empty `milestones/` and project-owned `docs/` starters. `devflow-planning-milestone` creates the milestone plan and feature identity; `devflow-engineering-specify` fills the **same** `feature.md` with behavior and ACs. All feature-specific technical design, tests, task plan, implementation record and verification reports share the same feature folder. `devflow-quality-release` composes the milestone verification with integration evidence. Legacy `development-steps/` and `artifacts/` are preserved for explicit owner-approved reconciliation and are not silently migrated.

See [target project structure](docs/reference/target-project-structure.md) and [artifact contracts](shared/artifact-contracts.md).
