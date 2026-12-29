# Context and memory — host-assisted practice

CoreBase DevFlow keeps stable project/skill instructions separate from volatile task context and provides a deterministic 4-verb Context CLI (`get`, `assemble`, `handoff`, `metrics`). The coding host controls model context, compaction, and provider caching.

## Core principles

- Keep volatile task status, diffs, and logs out of `AGENTS.md` and `SKILL.md`.
- Start with `AGENTS.md`, `docs/index.md`, and `docs/project/project-profile.md` as navigation routers; load only applicable sections.
- A `NOT_STARTED` starter supplies structure only—never approved requirements or completion evidence.
- Never drop mandatory (`required` or applicable `conditional`) inputs for a byte budget; report `BLOCKED` if missing or stale.

## Avoid duplicate task reads

Include the selected task ID in the first slim assembly. The `# task=` line contains the nonempty scope, plan approval, execution and verification states, and full `expected` ledger digest. It does not grant permission. Reuse that digest only until the next mutation; take the replacement from the mutation response. Reload after a conflict. Request task details for changed files, evidence or history, not merely to repeat the scope. Resolve blockers and continuation before proceeding.

Compare `implementation_stdout_bytes` in the installed feature benchmark. Count only calls the workflow actually needs, not every diagnostic call in the fixture. Stdout bytes exclude host instructions, conversation replay, reasoning, cache billing and model output; they are not tokens or cost.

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

# Transfer references or resume interrupted work
./.corebase-devflow/bin/corebase-devflow context handoff --create --validate --format slim --work-id FEAT-001 --skill devflow-engineering-specify
./.corebase-devflow/bin/corebase-devflow workflow resume --work-id FEAT-001 --format slim
./.corebase-devflow/bin/corebase-devflow context handoff --resume --format slim --work-id FEAT-001 --skill devflow-engineering-specify --record .corebase-devflow/cache/handoffs/FEAT-001/devflow-engineering-specify.json
```

Exit codes: `0` = retrieved/checked, `1` = invalid input/error, `2` = CLI usage error, `3` = partial/missing/stale/review required. `context assemble` includes deterministic `runtime_metrics`, honors `.corebase-devflow/paths.json` (`docs_root`), scopes `--delta --session-id ID` cache entries per continuing host session, skill, and excerpt selection, and surfaces a lightweight `memory_index` pointer when `{docs_root}/project/memory/INDEX.md` has content. Output redaction is best-effort; host secret controls remain essential.

### One portable reply, two machine views

Create/resume default to a slim acknowledgement or exception list. Scripts needing full references use `--format json`. A receipt cache is replaceable and not a verified report. A missing source plan is `NOT_SUPPLIED`; resume checks the artifact but returns review required (3). Check the original inputs with fresh assembly. Do not invent a source plan to get a clean result. Include the seven [portable fields](../../shared/policies/workflow-and-handoffs.md) once, with a resolvable detailed source reference or inline sources. Never paste the complete receipt as a second reply.

For actual interruption use `workflow resume`, not a stack of status commands. The compact summary is for orientation; it reports recorded states, not new verification. On omitted details, resolve review findings before acting. See the [handoff design and benchmarks](../specs/handoff-optimization.md).

## Resolve a missing input

1. Rerun with `--format json` to inspect `reuse_plan.blockers`, `assembly_blockers`, and retrieval status. A ledger-backed implementation or verification needs `--task-id T001` for the selected task.
2. Bind an existing source with `--source ROLE=PATH`. If the role is conditional and genuinely inapplicable, record the reason with the work item and pass `--not-applicable ROLE`. Resolve stale sources against the current revision before continuing.
3. Use a heading or symbol selector when the source exceeds the context budget. Follow any retrieval continuation cursor and retain mandatory inputs. See the [shared context protocol](../../shared/policies/context-selection.md) for selection and stop rules.

## Telemetry & cache accounting

`corebase-devflow context metrics --selection FILE` measures selected excerpt bytes and validates caller-supplied `host_telemetry` (`input_tokens`, `cached_tokens`, `cache_write_tokens`, `turns`, `accepted_tasks`, `cache_accounting: "total-input"`). Missing metrics remain `NOT_MEASURED`; local byte counts are never reported as billed tokens. See [context selection](../../shared/policies/context-selection.md#measurement-and-normalized-cache-accounting).

## Durable project knowledge

Store verified, source-backed findings under `docs/knowledge/` via `devflow-system-knowledge` using structured `(Cue, Lesson, Evidence)` triples, explicit `domain` vs. `invariant` scope, canonical paths, revisions, review triggers, and supersession pointers. Maintain `docs/knowledge/INDEX.md` so downstream skills (`investigate`, `specify`, `implement`) can scan cues on demand and load only relevant memory records. Never store secrets, raw transcript dumps, or unverified assumptions as binding rules. Inline `devflow-context-json` blocks are validated by `corebase-devflow check --work-id ID`.

## Operation budgets and reuse

L0 is the stable host and core protocol. L1 selects scope, L2 retrieves required engineering excerpts, L3 summarizes evidence and L4 expands a specific failure, conflict or insufficient excerpt. L0 and L4 are operating guidance, not new stored records. Reuse the skill entry once and follow only applicable policies and templates. Reference canonical decisions rather than copying content between artifacts.

`context get` and `context assemble` accept `--budget auto` or an explicit profile. Omitting the option preserves previous limits. Profiles set **selected source excerpt / rendered response** ceilings in KiB, not model token guarantees:

| Profile | KiB | Auto selection |
|---|---:|---|
| scope | 4 / 8 | Task or outline |
| engineering | 12 / 24 | Default sources and assembly |
| evidence | 8 / 16 | Verification assembly or evidence summary |
| deep | 32 / 64 | Check ID or Git diff |

A single Python `--symbol` lookup can use up to 80 lines within the excerpt and response budgets; `--max-lines` overrides this. Batches and assembly retain the 25-line default. Overlapping selectors can point to identical lines above in the same response. Independent verification always retrieves its selected sources even with `--reuse-session`; use a fresh authorized session to avoid bias.

Explicit CLI byte limits override profiles. Excerpt budgets apply to source batches; response limits cover the whole rendered result. Do not treat a partial response as complete. Narrow selectors or raise a limit deliberately. Slim evidence lists check IDs, outcomes, freshness and omissions. Inspect failed checks by ID and retrieve JSON for commands and full metadata. For more than eight tasks, compact resume shows the count, delivery state and focus task, not a ledger dump.

`context assemble --reuse-session ID` opts into a separate cross-skill namespace. Use only if earlier text is still available to the same host in this work item. Use a fresh session after compaction; never reuse across independent evaluators. A cache miss is safe. Symbol keys include bounded, statically resolved one-hop local import digests (Python relative and JS/TS local imports); this cannot establish transitive freshness or detect every dynamic dependency. Reinspect related decisions when scope changes.

JSON `runtime_metrics` records requested selectors, returned excerpts, selected bytes, budgets, deduplication, reuse, projected roles, blockers and continuation. These are pre-render counts, not proof of host delivery. Assembly compares selected Markdown lines, including reused documents, for opposite `must`/`shall` polarity under the same AC/REQ/FR/NFR ID, subject and action. A match requires review; absence is not proof of semantic consistency. Example: `AC-1: Clients must send timestamps.` versus `AC-1: Clients must not send timestamps.`

For a specific task use `context get --work-id ID --task-id T001 --format slim`. Stale findings show affected paths and reasons first; request JSON when additional findings are omitted. Add `--evidence` to inspect check summaries, then `--check-id RUN-001` for an original excerpt. Recorded verification is historical; a current log alone does not establish fresh independent verification. Retrieve a policy section with `context get --policy task-workflow.md --heading "Scope review" --format slim` rather than loading unrelated sections.

## Offline cost checks

Run `python3 tools/context_cost.py` for a synthetic 1,000-file explicit-selector benchmark and per-skill entry sizes (core protocol + skill + procedure, excluding templates). `--files 10000` increases tree size. The gate checks exact symbol content, absence of distractor bodies, deduplication, a 1 KiB slim fixture limit and 12 KiB per entry. The installed feature fixture separately caps selected-task slim stdout at 1,100 bytes. These thresholds are fixture-specific, not universal context ceilings.

Optional `--model MODEL` counts the three instruction files separately using a user-installed `tiktoken`; its encoding data may require network access on first use. No tokenizer runs in the default suite. Counts exclude host wrappers, tools and history; they are not provider usage. For actual cache accounting supply host telemetry with `host_id`, `provider_id`, `model_id`, normalized `input_tokens`, disjoint `cached_tokens` and `cache_write_tokens`, and `cache_accounting: total-input` to `context metrics`. Missing observations remain unmeasured.

## Avoid paying for the same context twice

Read the selected skill, shared protocol and procedure. In a continuing session, do not request another copy of unchanged instructions still visible to the host. Never assume visibility across hosts, independent reviews or compaction. Reload if uncertain. For state definitions consult `engineering-integrity.md` → `States and evidence` on demand.

- [Reuse the task digest](#avoid-duplicate-task-reads) while current. After an interruption, follow [session recovery](session-management.md) and recheck original evidence and permissions.
- Expand by unresolved requirement, symbol or failing check. Do not load every template, serialize the whole task ledger, or replay entire logs as a default. Never omit required context to fit a budget.

`python3 tools/context_cost.py --session` runs the isolated installed fixture. `scripted_cli_output` includes diagnostics and comparison-only calls. `response_comparison` identifies that subset and compares projections of the **same** observations without replaying writes. The implementation subtotal covers one assembly, start, two checks, progress, finish and handoff. It excludes setup, approvals, independent verification, and benchmark-only calls. `--model gpt-4o` additionally measures tokenizer counts with optional tiktoken (encoding data may be downloaded). Fixture budgets flag regressions, never cap real failure details.

`python3 tools/context_cost.py` reports `instruction_workflow` for five example manual selections (specify, design, tasks, implement, verify). `cold_bytes` counts all three instruction files at every entry; the regression ceiling is 23,000 bytes (17,500 with one protocol read; 1,500 for the protocol itself). The separate `starter_agents_bytes` ceiling is 9,600 bytes for the kit’s default `AGENTS.md`, not adopter instructions. `all_description_bytes` measures the 16 description lines (1,250-byte ceiling). They are already included in `all_entry_bytes`, which sums all 16 cold entries. These numbers exclude the kit’s human-facing `docs/` tree. `single_protocol_read_bytes` models a single shared protocol read, not a reason to share sessions with an independent reviewer. Neither includes project bodies, templates, host prompts, tool output, conversation replay, retries or generated text. `context_samples` separately measures cold, repeated, changed and reset assemblies, nested symbols, four task policy sections and the Markdown template inventory. These fixtures are not additive estimates of one request. Measure actual uncached input and cost per accepted task with the [pilot protocol](live-pilot-evaluation.md).
