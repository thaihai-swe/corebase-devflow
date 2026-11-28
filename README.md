# CoreBase DevFlow

CoreBase DevFlow combines an **AI Software Engineering Harness**, a **Project Documentation and Template Kit**, and a **Context Engineering Harness**. Sixteen manually invoked skills use lean JSON contracts, reusable templates, canonical JSON task ledgers, and a **zero-dependency Python 3.9+ stdlib runtime**. The host supplies the model, context window, file tools, and execution permissions; the adopter repository owns code, documents, and evidence.

> **New here?** Start with the 1-page **[5-Minute Quickstart & Prompt Cheat Sheet](QUICKSTART.md)** or the full **[New Team Member Onboarding Guide](docs/user-guide/onboarding-guide.md)**.

## Install skills in an existing project

```bash
bash /absolute/path/to/corebase-devflow/install.sh --target /path/to/project
```

Defaults: plain Python 3.9+ (no `uv` or `pip install` needed), `--host codex` (`.agents/`), `--apply`, and project foundation scaffolding (`--init`). `--host claude` installs into `.claude/` with `disable-model-invocation: true` and `allowed-tools` derived from each skill's `tool_profile`. Use `--upgrade`, `--dry-run`, `--validate`, `--template-diff`, `--no-init`, or `--uninstall` as needed. Managed files are protected by a SHA-256 manifest in `.corebase-devflow/manifest.json` and version-stamped in `.corebase-devflow/VERSION`.

## Choose an engineering workflow

- **New project:** `devflow-product-init` → `devflow-product-discover` → `devflow-product-define` → `devflow-architecture-design` → optional planning.
- **Known feature:** `devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.
- **Quick fix, brownfield feature, or high-risk change:** run `./.corebase-devflow/bin/corebase-devflow workflow route --profile quick|standard|high-risk [--risk security]` or see [skill selection](docs/user-guide/skill-selection.md).

Every stage requires a separate explicit user invocation (`$devflow-*` in Codex or `/devflow-*` in Claude Code). A broad end-to-end request never authorizes automatic chaining; skills suggest the next manual stage.

## Local runtime CLI

Run directly from the adopter project root (POSIX `.corebase-devflow/bin/corebase-devflow` or Windows `.corebase-devflow\bin\corebase-devflow.cmd`):

```bash
./.corebase-devflow/bin/corebase-devflow doctor
./.corebase-devflow/bin/corebase-devflow workflow init-work --type FEAT --slug example
./.corebase-devflow/bin/corebase-devflow context get --file src/module.py --symbol function_name --with-imports --format slim
./.corebase-devflow/bin/corebase-devflow context assemble --work-id FEAT-001 --skill devflow-engineering-design --format slim
./.corebase-devflow/bin/corebase-devflow check --work-id FEAT-001
```

Opt in to an unqualified command in your current shell via `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"`. See [runtime interfaces](docs/reference/runtime-interface.md).

## Documentation

[Documentation index](docs/README.md) · [Product](docs/product/product-overview.md) · [Requirements](docs/requirements/product-requirements.md) · [Architecture](docs/architecture/architecture-overview.md) · [Design](docs/design/skill-system-design.md) · [Workflows](docs/workflows/workflow-overview.md) · [Installation](docs/user-guide/installation.md) · [Practical examples](docs/user-guide/practical-examples.md) · [Target project structure](docs/reference/target-project-structure.md) · [Live pilot evaluation](docs/user-guide/live-pilot-evaluation.md)

Core contracts: [core protocol](shared/core-protocol.md) · [artifact contracts](shared/artifact-contracts.md) · [task workflow](shared/task-workflow.md) · [progressive context](shared/context-selection.md#three-retrieval-levels-within-the-eight-phases) · [prompt caching boundaries](shared/context-selection.md#stable-instructions-and-host-managed-prompt-caching)

## Artifact-first work, canonical JSON task ledger & boundaries

- Standalone work lives under `artifacts/{work-id-and-name}/` (`FEAT-001`, `BUG-001`, `EN-001`) without requiring milestones.
- Structured task plans use `implementation-tasks.json` (schema v2) with deterministic updates, `task approve --actor --note`, `task check --run`, and `task verify --from-report`. Existing schema-v2 YAML task files remain readable via a built-in pure-stdlib reader.
- Kit `docs/` are never copied into adopter repos; `--init` scaffolds 11 `NOT_STARTED` project starters plus `AGENTS.md` and preserves all existing user files.
- Boundaries: DevFlow does not enforce host permissions, auto-invoke skills, manage host context windows, or grant human approval. Structural `PASS` (`exit 0`) is never a production or semantic certification.

## Maintainer checks

Plain Python 3.9+, zero third-party installs:

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 -m unittest discover -s tests -v
python3 tools/evaluate_pilot.py --dry-run
```

See the [pilot guide](docs/user-guide/live-pilot-evaluation.md#optional-paired-run-observation-comparison-maintainer-utility) and [enforcement boundaries](docs/architecture/architecture-overview.md#enforcement-and-execution-boundaries).
