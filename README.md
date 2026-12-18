# CoreBase DevFlow — Repository-Native Specification-Driven Engineering Harness

**Keep the code in sync with the spec.**

Start with one question. For example, in Codex:

- `$devflow-engineering-investigate Why does retrying a cancellation issue two refunds? Reproduce it without changing code.`
- `$devflow-engineering-specify Define cancellation rules using our current API. Which decision needs an owner?`
- `$devflow-quality-verify Check FEAT-001 against the original evidence. Would the tests catch a duplicate refund?`

These are alternatives, not steps. For interrupted work, [check what is safe to resume](docs/guides/adaptive-work.md#continue-safely).

CoreBase DevFlow helps AI coding agents understand existing systems, produce testable specifications, implement authorized changes, verify actual outcomes and keep engineering knowledge current throughout the software lifecycle.

> The AI provides intelligence. DevFlow provides engineering discipline. The repository preserves knowledge. Evidence establishes confidence. Humans retain authority.

The [five pillars](docs/specs/product-and-requirements.md#product-identity-and-positioning) are Living Knowledge, Adaptive Workflow, Context Engineering, Reliable Execution and Engineering Assurance.

You invoke one of 16 skills at a time. The skills use a **zero-dependency Python 3.9+ runtime** to assemble relevant context, apply templates, and track tasks in JSON ledgers. You don’t need to run internal CLI commands. Your coding host provides the model, file tools, and execution permissions.

**Try the [specification workflow](docs/guides/specification-driven-development.md).** Ask the agent to turn one request into observable criteria, identify the most consequential unanswered question and stop before coding. Then [inspect engineering status](docs/guides/reliable-execution.md#engineering-status) to see which criteria have tests, tasks and fresh verification.

Install in an existing project:

```bash
bash /absolute/path/to/corebase-devflow/install.sh --target /path/to/project
```

- [Choose the smallest safe workflow](docs/guides/adaptive-work.md) — start with one intent, resume interrupted work and protect existing projects.
- [What makes DevFlow different?](docs/guides/what-makes-devflow-different.md) — specification-driven development and how to measure its value.
- [Architecture overview](docs/guides/architecture-overview.md) — how the host, skills, runtime and project evidence fit together.
- [Quickstart](QUICKSTART.md) — installation, host discovery and your first skill.
- [Onboarding guide](docs/guides/onboarding.md) — skill-first walkthrough of all 16 skills.
- [Workflow playbook](docs/guides/workflows.md) — feature, bug-fix, greenfield, brownfield, milestone, and recovery flows.
- [Optional tools](docs/guides/installation-and-setup.md#optional-providers-and-host-integration) — Context Mode for large tool outputs, GitNexus MCP for code relationships. Neither is required.
- [Documentation index](docs/README.md) — guides, reference, and diagrams.
- [Maintainer guide](docs/specs/README.md) — specifications and contract checks.

## Artifact-first work, canonical JSON task ledger & boundaries

- Standalone work lives under `artifacts/work/{work-id-and-name}/` (`FEAT-001`, `BUG-001`, `EN-001`) without requiring milestones.
- Structured task plans use `implementation-tasks.json` (schema v2) with deterministic updates, `task approve --actor --note`, `task authorize`, `task next`, `task graph`, `task check --run`, and `task verify --from-report`.
- Kit `docs/` are never copied into adopter repos; `--init` scaffolds 8 `NOT_STARTED` project starters (7 under `docs/` + 1 under `.corebase-devflow/config/`) plus `AGENTS.md` and preserves all existing user files.
- Boundaries: DevFlow does not enforce host permissions, auto-invoke skills, manage host context windows, or grant human approval. Structural `PASS` (`exit 0`) is never a production or semantic certification.

## Evaluations & context metrics

CoreBase DevFlow ships offline skill boundary evaluations, transport/context benchmarks, and a pilot observation comparator using Python 3.9+ stdlib only:

- **Skill boundary & rubric evals (`evals/skills/*.json`):** `python3 tools/run_skill_evals.py --mode dry-run` validates all **16 skills** across **52 scenarios** (`52/52 PASS` offline synthetic boundary checks; supports `--mode live` for opt-in `claude`/`codex` runs).
- **Context transport benchmark (`tools/assess_quality.py --benchmark-transport`):** On the 8-source synthetic fixture (5 repeats), `batch_slim` (`--format slim`) reduces median payload from **8,726 bytes / 8 calls / 380.62 ms** (`individual_default`) and **6,949 bytes / 1 call / 56.07 ms** (`batch_default`) down to **1,925 bytes / 1 call / 52.86 ms**.
- **Scripted feature context benchmark (`tools/assess_quality.py --benchmark-feature`):** Selects **113 bytes** of relevant source text from **3,754 full source bytes** (`~57.35 ms` fresh assembly).
- **Live pilot comparison (`tools/evaluate_pilot.py`):** Compares externally observed `baseline` vs. `devflow` runs (`devflow-pilot-observations-v2`) across tokens, cache reads/writes, turns, cost, and acceptance pass rates; see [Live pilot evaluation](docs/guides/live-pilot-evaluation.md).

> **Scope note:** Dry-run evals and offline benchmarks measure deterministic file-boundary invariants and payload sizes (`model_executed: false`, `actual_model_tokens: NOT_MEASURED`, `semantic_review: NOT_EVALUATED`). Live model token/cost and semantic quality require external pilot runs.
