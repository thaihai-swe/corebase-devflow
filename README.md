# CoreBase DevFlow

CoreBase DevFlow combines an **AI Software Engineering Harness**, a **Project Documentation and Template Kit**, and a **Context Engineering Harness**. Sixteen manually invoked skills use shared contracts, reusable project document templates, canonical work artifacts and selective three-level retrieval. The host supplies the model, context window, file tools and execution permissions; the adopter repository owns code, documents and evidence.

## Install skills in an existing project

```bash
bash /absolute/path/to/corebase-devflow/install.sh --target /path/to/project
```

Defaults: Python 3.9+ for installer, `--host codex` (install root `.agents/`), `--apply`, and project foundation initialization. `--host claude` installs to `.claude/`. Use `--dry-run`, `--validate`, `--no-init`, or `--uninstall` as needed. Installation creates missing starter files and **never overwrites project documents**. Installed managed files are protected by a SHA-256 ownership manifest. Manual-only invocation is specified in every skill and its JSON contract. Each skill declares explicit manual invocation. Actual host loading and policy enforcement must still be checked in each installed host.

## Choose an engineering workflow

- **New project:** `devflow-product-init` → `devflow-product-discover` → `devflow-product-define` → `devflow-architecture-design` → optional planning.
- **Known feature:** `devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.
- **Bug fix, architecture change, milestone or existing code:** select a quick-fix, standard or high-risk route using [skill selection](docs/user-guide/skill-selection.md). Verification and required approvals are never skipped.

Within an explicitly invoked implementation skill, work through bounded inspect → baseline → edit → test → diagnose → correct cycles as authorized. Stop for material scope, design, security or permission changes; ordinary corrections do not invoke another skill.

Every stage requires a separate explicit user invocation (`$devflow-*` in Codex or `/devflow-*` in Claude Code). A broad end-to-end request does not authorize chaining. Skills can only suggest the next manual stage.

A useful first prompt: “Use `devflow-product-discover` to inspect this repository's existing code and project documents. State observed facts with source paths and revisions, open questions and blockers. Do not change code.”

## Documentation

All 16 skills include `references/contract.json` with required/conditional inputs, output ownership, context profiles and suggestion-only handoffs. See [skill design](docs/design/skill-system-design.md) and [context and knowledge design](docs/design/context-knowledge-design.md). Mandatory sources are resolved before optional exploration; conflicts and blockers are reported, and continuity is kept in project-owned artifacts.

[Documentation index](docs/README.md) · [Product](docs/product/product-overview.md) · [Requirements](docs/requirements/product-requirements.md) · [Architecture](docs/architecture/architecture-overview.md) · [Design](docs/design/skill-system-design.md) · [Workflows](docs/workflows/workflow-overview.md) · [Getting started](docs/user-guide/getting-started.md) · [Target project structure](docs/reference/target-project-structure.md) · [Live pilot evaluation](docs/user-guide/live-pilot-evaluation.md)

For accurate claims, distinguish the [architectural enforcement boundary](docs/architecture/architecture-overview.md#enforcement-and-execution-boundaries), [deterministic validation evidence tiers](docs/design/validation-design.md#validation-evidence-tiers), and [live pilot sequence](docs/user-guide/live-pilot-evaluation.md#minimal-reproducible-validation-sequence). No static document or runtime command proves real host execution or human approval.

Kit source `docs/` is **not** copied to adopter projects. A new project receives 11 independently owned documentation starters, `AGENTS.md` and an empty `artifacts/` root. Existing files are preserved. Numbered or alternate documentation layouts suppress foundation creation until owner reconciliation; managed host installation can continue. Default initialization fills missing starters, including previously deleted ones; use `--no-init` to preserve deliberate omissions. See [target project structure](docs/reference/target-project-structure.md) and [initialization rules](docs/user-guide/installation.md).

The documentation kit retains product, requirements, architecture, shared design, conventions, glossary and optional roadmap/provider foundations. `AGENTS.md`, `docs/README.md` and the project profile route context; agents select applicable sections rather than reading every starter. NOT_STARTED or empty mandatory sources remain unresolved. Template presence is never approval or completion.

## Maintainer checks

```bash
uv sync --locked
uv run --no-sync python tools/check_contracts.py
uv run --no-sync python tools/assess_quality.py
uv run --no-sync python -m unittest discover -s runtime -p 'test_*.py' -q
```

The installer puts the 16 skills in `<host>/skills/`, and one shared, host-independent context harness under `.corebase-devflow/`. The central ownership manifest protects updates across multiple hosts. The executable launcher calls allowlisted Python utilities for read-only context/assurance and explicitly authorized task updates; it never invokes skills. Run from the adopter project root:

Install uv separately, then explicitly prepare the optional runtime dependencies. This creates an isolated `.corebase-devflow/.venv` and does not change the application environment. The installer and launcher do not download dependencies.

```bash
uv sync --locked --project .corebase-devflow
./.corebase-devflow/bin/corebase-devflow --help
./.corebase-devflow/bin/corebase-devflow context symbol --file src/module.py --name function_name
./.corebase-devflow/bin/corebase-devflow validate artifacts --work-id FEAT-001
```

For the shorter command `corebase-devflow`, opt in to `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"` while in the project root; the installer does not change your shell settings. Optional provider tooling is described in [integrations](docs/user-guide/integrations.md).

## Boundaries

This kit does not enforce permissions, invoke skills automatically, sandbox commands, manage the host context window, store a context database or grant approval. Planned checks and documentation reviews are not executed test evidence. Structural test PASS is not a production-readiness certification. Actual host discovery and project outcomes remain externally dependent.

The project-local `corebase-devflow doctor` and `corebase-devflow assurance` commands provide read-only diagnostics, lifecycle, consistency, measurement and deterministic evaluation checks. They do not invoke skills or approve engineering outputs.

## Artifact-first standalone work with optional milestones

Start standalone work with an explicit `devflow-engineering-specify` invocation. It creates `artifacts/{work-id-and-name}/requirements.md`; applicable design, test, task, implementation and verification records follow in the same folder as work occurs. Use independent IDs such as `FEAT-001`, `BUG-001`, and `EN-001`; preserve existing project IDs. Select the shortest safe risk-based flow. An applicable project SRS is an input, not a prerequisite to invent. Installation creates empty `artifacts/`, not milestones or placeholder stage records.

Optional milestone plans live under `artifacts/milestones/{milestone-id-and-name}/` and reference canonical work paths without owning, renaming, or moving work folders. Independent release assessments live at `artifacts/releases/{release-id-and-name}/release-readiness.md`. Existing root `milestones/`, legacy `development-steps/`, and existing `artifacts/` content are preserved; artifact content is not inherently legacy. Migration requires explicit owner approval.

See [target project structure](docs/reference/target-project-structure.md) and [artifact contracts](shared/artifact-contracts.md).

Task planning and execution use one canonical `implementation-tasks.yaml`, deterministic updates, independent verification and explicit legacy migration. See [task workflow and runtime commands](shared/task-workflow.md).

The context harness provides three retrieval levels: selected task/scope, bounded engineering sources, and evidence on demand. Use `context task`, `reference`, `sources`, and `evidence` alongside the existing eight-phase protocol. See [progressive context rules and commands](shared/context-selection.md#three-retrieval-levels-within-the-eight-phases).


Reusable project/skill instructions stay separate from volatile task context. This is cache-friendly guidance; the coding host/provider controls actual prompt composition and cache reuse. The existing benchmark reports repository instruction bytes and synthetic repeated-invocation checks, not billed tokens or cache hits. Optional detailed telemetry in `context metrics` distinguishes normalized cache reads/writes and caller-reported cost per accepted task. See [cache boundaries and measurement](shared/context-selection.md#stable-instructions-and-host-managed-prompt-caching).

Read-only `impact analyze` traces explicit work dependencies and proposes revalidation. Optional project-owned `quality` gates record observed checks through canonical task state and block unsupported verification PASS. They do not grant approval or invoke skills. See [runtime interfaces](docs/reference/runtime-interface.md), [impact rules](shared/change-impact-rules.md), and [gate configuration](shared/quality-gates.md).

### Read-only engineering preflight

Use `./runtime/bin/corebase-devflow workflow preflight --project PATH --work-id FEAT-001 --human` to inspect a work item's existing artifact findings. Optionally provide previously captured digest mappings with `--expected-sources FILE`, and bounded impact selectors with `--changed-file PATH` or `--changed-id ID`. This composes existing utilities; it does not run AI skills, execute tests, or establish approvals. See [runtime interface](docs/reference/runtime-interface.md).

### Optional context efficiency utilities

`corebase-devflow context sources` supports exact Markdown heading selectors and a configurable selected-excerpt byte budget. `corebase-devflow context index` can build a bounded heading/Python-symbol index for explicitly selected files, with an optional digest-validated local metadata cache (`--write-cache`). These utilities cannot guarantee model token savings, semantic completeness, or cross-skill prompt reuse. Details: `docs/design/context-knowledge-design.md` and `docs/reference/runtime-interface.md`.

## Select a workflow and keep requirements current

From the adopter repository root, use `./.corebase-devflow/bin/corebase-devflow workflow route --profile standard` for a suggested manual route. `quick`, `standard`, `high-risk`, and `full` are guidance profiles; explicit `--risk security` (or sensitive-data, migration, public-interface, production) escalates quick/standard work. Each skill is still separately invoked. No profile waives applicable acceptance or evidence requirements.

For brownfield work, the optional inline requirement delta in `requirements.md` describes exact proposed changes to the current SRS. `workflow delta-preview --work-id WORK_ID` generates a non-mutating diff. The authorized project maintainer reconciles the SRS after verification and review; `workflow converge --work-id WORK_ID` checks declared cross-artifact consistency without approving work. `context assemble` combines automatic handoff reuse with selected bounded source excerpts. See [workflow design](docs/design/workflow-design.md), [artifact design](docs/design/artifact-design.md), and [runtime commands](docs/reference/runtime-interface.md).

Maintainers run `python -m unittest discover -s runtime -p 'test_*.py' -q` after preparing the pinned YAML dependency. The included kit CI configuration performs offline checks; hosted CI outcomes and model-token savings are not established by configuration alone.

## Maintainer evaluation

To compare externally recorded, matched host pilot observations without assuming missing values are zero, run `python tools/evaluate_pilot.py --input /tmp/pilot.json`. This does not call a model or prove engineering quality. See the [pilot guide](docs/user-guide/live-pilot-evaluation.md#optional-paired-run-observation-comparison-maintainer-utility).
