# Context and memory — host-assisted practice

CoreBase DevFlow keeps stable project/skill instructions separate from volatile task context and provides a deterministic 4-verb Context CLI (`get`, `assemble`, `handoff`, `metrics`). The coding host controls model context, compaction, and provider caching.

## Core principles

- Keep volatile task status, diffs, and logs out of `AGENTS.md` and `SKILL.md`.
- Start with `AGENTS.md`, `docs/README.md`, and `docs/project/project-profile.md` as navigation routers; load only applicable sections.
- A `NOT_STARTED` starter supplies structure only—never approved requirements or completion evidence.
- Never drop mandatory (`required` or applicable `conditional`) inputs for a byte budget; report `BLOCKED` if missing or stale.

## Using the 4-verb Context CLI

Run from the adopter project root using `./.corebase-devflow/bin/corebase-devflow context` (default to `--format slim` for minimal transport bytes):

```bash
# Level 1: Task projection & evidence summaries
./.corebase-devflow/bin/corebase-devflow context get --work-id FEAT-001 --task-id T001 --format slim
./.corebase-devflow/bin/corebase-devflow context get --work-id FEAT-001 --task-id T001 --evidence --failed-only --format slim

# Level 2: Bounded outlines, headings, symbols + imports, git diff, and policies
./.corebase-devflow/bin/corebase-devflow context get --file src/service.py --outline --format slim
./.corebase-devflow/bin/corebase-devflow context get --file src/service.py --symbol handle --with-imports --format slim
./.corebase-devflow/bin/corebase-devflow context get --section artifacts/work/FEAT-001-demo/requirements.md#Behavioral\ specification --format slim
./.corebase-devflow/bin/corebase-devflow context get --policy engineering-integrity.md --heading "Shared completion checks" --format slim
./.corebase-devflow/bin/corebase-devflow context get --git-diff HEAD --format slim

# Contract-driven assembly for a skill invocation
./.corebase-devflow/bin/corebase-devflow context assemble --work-id FEAT-001 --skill devflow-engineering-design --format slim

# Handoff creation, validation, compact summary, and resumption freshness check
./.corebase-devflow/bin/corebase-devflow context handoff --create --validate --work-id FEAT-001 --skill devflow-engineering-specify
./.corebase-devflow/bin/corebase-devflow context handoff --compact-summary --work-id FEAT-001
./.corebase-devflow/bin/corebase-devflow context handoff --resume --record .corebase-devflow/cache/handoffs/FEAT-001/devflow-engineering-specify.json
```

Exit codes: `0` = retrieved/checked, `1` = invalid input/error, `2` = CLI usage error, `3` = partial/missing/stale/review required. `context assemble` includes deterministic `runtime_metrics`, honors `.corebase-devflow/paths.json` (`docs_root`), scopes `--delta --session-id ID` cache entries per continuing host session, skill, and excerpt selection, and surfaces a lightweight `memory_index` pointer when `{docs_root}/project/memory/INDEX.md` has content. Output redaction is best-effort; host secret controls remain essential.

## Resolve a missing input

1. Rerun with `--format compact` to inspect `reuse_plan.blockers`, `assembly_blockers`, and retrieval status. A ledger-backed implementation or verification needs `--task-id T001` for the selected task.
2. Bind an existing source with `--source ROLE=PATH`. If the role is conditional and genuinely inapplicable, record the reason with the work item and pass `--not-applicable ROLE`. Resolve stale sources against the current revision before continuing.
3. Use a heading or symbol selector when the source exceeds the context budget. Follow any retrieval continuation cursor and retain mandatory inputs. See the [shared context protocol](../../shared/policies/context-selection.md) for selection and stop rules.

## Telemetry & cache accounting

`corebase-devflow context metrics --selection FILE` measures selected excerpt bytes and validates caller-supplied `host_telemetry` (`input_tokens`, `cached_tokens`, `cache_write_tokens`, `turns`, `accepted_tasks`, `cache_accounting: "total-input"`). Missing metrics remain `NOT_MEASURED`; local byte counts are never reported as billed tokens. See [context selection](../../shared/policies/context-selection.md#measurement-and-normalized-cache-accounting).

## Durable project knowledge

Store verified, source-backed findings under `docs/project/memory/` via `devflow-system-knowledge` using structured `(Cue, Lesson, Evidence)` triples, explicit `domain` vs. `invariant` scope, canonical paths, revisions, review triggers, and supersession pointers. Maintain `docs/project/memory/INDEX.md` so downstream skills (`investigate`, `specify`, `implement`) can scan cues on demand and load only relevant memory records. Never store secrets, raw transcript dumps, or unverified assumptions as binding rules. Inline `devflow-context-json` blocks are validated by `corebase-devflow check --work-id ID`.
