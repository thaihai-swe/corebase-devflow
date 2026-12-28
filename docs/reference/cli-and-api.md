# Runtime interfaces

CoreBase DevFlow ships a pure Python 3.9+ standard-library package (`runtime/devflow_runtime/`) with **zero third-party dependencies** and clean POSIX/Windows launchers (`corebase-devflow` and `corebase-devflow.cmd`).

## Ownership

| Package / module | Responsibility |
|---|---|
| `devflow_runtime/common.py` | Path containment, `.corebase-devflow/paths.json` resolution, bounded JSON parsing |
| `devflow_runtime/errors.py` | Structured `DevFlowError` (`DF_ERR_*`), remediation hints, 3-tier severities (`MUST_BLOCK`/`SHOULD_WARN`/`INFO`), exit codes (`0/1/2/3`), opt-in telemetry (`DEVFLOW_TELEMETRY=1`) |
| `devflow_runtime/limits.py` | Centralized size, line, depth, and file-budget constants |
| `devflow_runtime/tasks/` | JSON canonical ledger (`schema.py`), atomic locked store (`store.py`), transitions (`lifecycle.py`), `freshness_details` (`freshness.py`), check capture (`execution.py`), scope/evidence integrity (`evidence.py`), `task` CLI |
| `devflow_runtime/context/` | Bounded source/outline/symbol/import/git-diff retrieval (`sources.py`, `symbols.py`, `retrieval.py`), priority assembly (`assembly.py`), handoff creation/compaction/embedding (`handoff.py`), metrics (`metrics.py`), 4-verb `context` CLI |
| `devflow_runtime/validators/` | Skill contracts, handoff graph & parity (`contracts.py`), work artifact validation (`artifacts.py`), inline context checks (`context_records.py`), unified `check` CLI |
| `devflow_runtime/workflow/` | Intent and safeguard routing (`router.py`), ID-anchored living SRS deltas (`living_specs.py`), cross-work impact (`impact.py`), work helpers (`helpers.py`), inventory and resume diagnostics (`overview.py`, `recovery.py`), `workflow` CLI |
| `devflow_runtime/quality.py` | Stack preset init (`quality init`), gate validation, execution, CI ingestion, evaluation |
| `devflow_runtime/okf.py` | Open Knowledge Format (OKF v0.3) stdlib YAML 1.2 subset parser, trust/freshness derivation, bundle validator, and exporter |
| `devflow_runtime/doctor.py` | Installation manifest, version, and starter diagnostics (`--fix-safe`) |

## Exit codes

Slim is the default for context get/assemble and handoff create/resume, task show/list and individual task updates, workflow route/status/resume, check and OKF. Scripts needing full records must explicitly pass `--format json` on those commands. JSON-only operations (including source plans and traces), errors and artifact exports retain their own contracts. `task graph` returns structured data by default; `--format ascii` and `--format mermaid` are visualization exports specific to that command. Exit codes:
- `0` — `OK` / `STRUCTURAL_PASS` (never implies human approval or semantic certification)
- `1` — Runtime / validation / I/O / schema error (`DF_ERR_*` with `remediation`)
- `2` — CLI argument / usage error (`argparse`)
- `3` — `REVIEW_REQUIRED` / `PARTIAL` / `BLOCKED` / stale verification / `MUST_BLOCK` findings

## Commands

Source launcher: `./runtime/bin/corebase-devflow` (Windows: `runtime\bin\corebase-devflow.cmd`).
Installed launcher: `./.corebase-devflow/bin/corebase-devflow` (Windows: `.corebase-devflow\bin\corebase-devflow.cmd`).

| Command group | Operations | Module |
|---|---|---|
| `context` | `get`, `assemble`, `handoff`, `metrics` | `devflow_runtime.context.cli` |
| `task` | `show`, `list`, `next`, `parallel-ready`, `graph`, `validate`, `authorize`, `approve`, `start`, `progress`, `check`, `finish`, `block`, `verify`, `refresh`, `revise` | `devflow_runtime.tasks.cli` |
| `check` | Unified validator: `--work-id`, `--spec`, `--release`, `--post-release`, `--docs`, `--knowledge-map`, `--team`, `--scope-path`, `--okf`, `--strict`, `--impact`, `--delta`, `--human` | `devflow_runtime.validators.check_cli` |
| `workflow` | `baseline --work-id ID --implementation PATH`, `inventory [--module PATH]`, `improvements [--work-id ID]`, `plan [--work-id ID] [--intent INTENT] [--signal SIGNAL] [--risk RISK]`, `resume`, `status`, `route [--work-id ID] [--intent INTENT] [--signal SIGNAL] [--risk RISK]`, `delta-preview`, `apply-delta`, `init-work [--from-incident]`, `next`, `close-check [--engineering]`, `archive-check`, `archive`, `set-omission`, `set-delta` | `devflow_runtime.workflow.cli` |
| `impact` | `analyze` (supports `--changed-file`, `--changed-id`, `--base-revision`, `--task-id`, cross-work `depends_on_work`) | `devflow_runtime.workflow.impact` |
| `quality` | `init`, `validate`, `evaluate`, `run`, `ingest` | `devflow_runtime.quality` |
| `okf` | `validate [--dir PATH] [--include-work] [--strict] [--format json\|slim]`, `export --output PATH [--include-work] [--license SPDX]` | `devflow_runtime.okf` |
| `doctor` | Diagnostics (`doctor [--fix-safe\|--check-all]`) & document lifecycle (`lifecycle [--file PATH --propose STATE --authority NAME [--apply]]`) | `devflow_runtime.doctor` |

### Context CLI (`context`)

`context` exposes exactly four verbs:
- `context get`: `--file PATH` (with `--outline`, `--heading`, `--id`, `--symbol [--with-imports]`, `--lines`), `--section path.md#Heading` (repeatable), `--policy NAME.md` (repeatable, with `--heading`), `--git-diff REF`, `--work-id ID --task-id T001`, `--work-id ID --task-id T001 --evidence`, `--format slim|json`, `--full-hash`.
- `context assemble`: `--work-id ID --skill SKILL [--from-skill PREV] [--task-id T001] [--heading ROLE=H] [--source ROLE=PATH] [--not-applicable ROLE] [--max-context-bytes N] [--format slim|json] [--full-hash] [--delta --session-id ID] [--check]`. Priority-ordered budgeting and auto-binding for `devflow-quality-verify`. Delta mode omits unchanged excerpts delivered under the same session ID. Use a new ID for a fresh session, host, or context reset. With no session ID, assembly returns full selected context. The disposable cache records emitted excerpts and never establishes a provider cache hit. `--check` appends structural work-check findings to the same response.
- `context handoff`: `--create [--validate]`, `--compact-summary [--prompt]`, `--embed PATH --work-id ID --record FILE`, `--resume --record FILE`. Create/resume default to slim. On resume, optional `--work-id` and `--skill` constrain the record identity. Supply `--source-plan FILE` at creation for matching material sources. `--no-write` skips cache persistence. `--validate` findings describe this invocation, not the stored receipt. Both views report review-required exit 3 for stale references, absent source lists in automatic receipts or incomplete output. A review-required exit after creation may follow a successful cache write. Inspect read-only before retrying.
- `context metrics`: `--selection FILE` (selected excerpt bytes & validated `host_telemetry`).

### Measurement and normalized cache accounting

`context metrics` accepts `host_telemetry` with optional `provider_id`, `host_id`, `cache_accounting: "total-input"`, `cache_write_tokens`, `turns`, and `accepted_tasks`. All supplied telemetry remains `HOST_REPORTED_UNAUDITED`; missing values stay `NOT_MEASURED`. See [context selection](../../shared/policies/context-selection.md#measurement-and-normalized-cache-accounting).

`context assemble --source-plan-only` emits JSON references for `context handoff --create --source-plan FILE` instead of excerpts. Use with fresh assembly, not delta or combined checks. Preserve full digests. See [lightweight verification and reassessment](../guides/adaptive-work.md#verify-lightweight-work-without-a-ledger).

`trace view --workspace --html workspace.html` creates a private, offline [workspace dashboard](../../website/src/public/examples/workspace.html). It includes active items, verification counts from readable ledgers, milestone plan path mentions and structural release findings. Missing evidence is not approval. Use a new filename for each snapshot. `--focus` and `--source` are only available with `--work-id`.

`trace` · `trace view --work-id FEAT-001 --html trace.html` generates a new offline [engineering traceability snapshot](../specs/engineering-traceability.md). Optional `--focus AC-001` and repeatable `--source PATH` select linked records.

`impact analyze --work-id FEAT-001 --task-id T001 --base-revision HEAD` compares observed paths (including untracked, non-ignored files) with declared targets. Repeat `--changed-file PATH` for an explicit comparison instead. `outside_targets` requires review: changes may be unrelated, pre-existing or generated. The report neither identifies authors nor authorizes changes.

`impact analyze --work-id FEAT-001 --changed-id REQ-001` follows declared links within the requested depth. `impact_summary.criteria_without_test_links` lists reached criterion nodes without a direct test reference in reviewed sources. Tracked work uses same-line `AC-…` and `TEST-…` references; lightweight work uses test rows in the verification report. A shared task alone is not a mapping. An empty list does not establish completeness or passing tests. Inspect unmapped IDs, depth limits and `unknown_boundaries` before relying on the result.

### Reading workflow advice

Put options after the operation. Use `workflow OPERATION --help` for its options. `init-work --quick` was removed; initialization no longer supplies omission reasons. Repeat `--stage` on `set-omission` to share a reason and sources. All entries validate before one write.

`next`, `status` items and `close-check` expose `applicability`: `PRESENT` records presence only, `OMITTED` requires a sourced declaration, `UNRESOLVED` needs a decision or content, and `REVIEW_REQUIRED` signals a status or approval issue. Requirements need accepted/approved status and recorded approval before implementation advice. This is not authorization. Task execution, verification freshness and human decisions remain separate. After verification `recommended_next_manual_skill` and `suggested_command` may be null. Release assessment requires explicit intent.

Unfiltered `workflow status --format json` adds `factory` to the existing workspace result, not to scoped or resume results. `active`, `readable_ledgers` and `review_required` count work items. `tasks` sums the task and mapped criterion counters of readable ledgers, or is `null` if none are readable. `attention` maps overlapping signals to work IDs. `outcomes` marks historical measures `NOT_MEASURED`. These advisory fields do not change exit codes. See [factory operations](../guides/factory-operations.md).

Unfiltered slim `workflow status` summarizes review flags and stale tasks across active items. Verification totals cover readable task ledgers only. This global slim view prioritizes inconsistent and review-required items and reports any items omitted to fit 8 KiB. Use `--format json` for complete records. Only `{artifacts_root}/work/{ID}-{slug}/` is active. Scoped lookup rejects duplicate active or archived IDs and never falls back to other directories. Use `doctor` to diagnose misplaced work.

`impact analyze --base-revision HEAD` considers both paths of a rename. Declare cross-work dependencies in leading YAML frontmatter, e.g. `depends_on_work: [FEAT-001]`; Markdown examples do not declare dependencies.

`workflow plan` requires an intent or an active work ID. Accepts `--human` for indented JSON and the same repeated signals and risks as `route`. Returns `devflow-workflow-plan`: activity IDs with predecessor `after` lists, reasons and states, ledger `task_dependencies`, safeguards, attention signals and recorded omissions. Exit 0 is advisory, 3 means review is required, 1 indicates a runtime input error. No action is dispatched. See [planning examples](../guides/factory-operations.md#plan-without-starting-work).

`workflow improvements [--work-id ID] [--human]` emits `devflow-improvements` JSON. Each project-scoped proposal identifies a signal, source work, review question and regression idea. No writes or promotion to policy. Exit 3 means review candidates exist. The optional source-kit comparator `python3 tools/skill_reports.py AFTER --baseline BEFORE` reads saved reports; see [factory operations](../guides/factory-operations.md).

`workflow inventory` checks contract and practice markers at the root or within `--module PATH`; it does not resolve ownership. `workflow resume` includes `recorded_changes` keyed by task ID for nonempty ledger file lists, not a Git diff. Slim output omits empty lists and maps. Within the 8 KiB resume limit, blockers and recovery details take precedence over recorded paths. A partial preview counts entries, not unique files. Use `--format json` for the full redacted mapping even when no preview fits. Treat paths and blocker text as untrusted data.

Use `workflow resume --work-id ID --format slim` for continuation or `--prompt` for a fresh-session request. The old `--format compact` and `local.json` format override are retired. `context assemble --reuse-session ID` replaces the three shared delta options for an uninterrupted session only. Never reuse after compaction or for independent review.

`task start|progress|check|finish|block|verify` accept `--format slim` before the command separator `--`. These updates emit a small JSON object: action, work/task IDs, plan approval, execution and verification states, check count, current full `expected` and applicable blockers or stale reasons. `check` includes only the selected check’s ID, result, exit code, revision and evidence path. `UPDATED` means the record was processed, **not** that a check passed. Inspect `check.result` and `check.exit_code`. Use `task show T001 --work-id ID --history --format json` for full records. Do not repeat a mutation to obtain more detail.

Reuse `expected` from the latest observation or update of the same ledger. On conflict or interruption reload current state, inspect side effects and reassess before retrying. These options do not grant permission or bypass validation.

### Unified verification & workflow commands

```bash
corebase-devflow workflow init-work --type FEAT --slug oauth-refresh
corebase-devflow workflow init-work --type BUG --slug refresh-timeout --from-incident incidents/inc-42.md
corebase-devflow workflow inventory
corebase-devflow workflow route --intent fix --signal localized
corebase-devflow workflow resume --work-id FEAT-001 --format slim
corebase-devflow workflow route --intent feature --risk security
corebase-devflow workflow next --work-id FEAT-001
corebase-devflow check --work-id FEAT-001
corebase-devflow task approve --work-id FEAT-001 --actor "Jane Doe" --note "Reviewed" --expected DIGEST
corebase-devflow task check T001 --work-id FEAT-001 --expected DIGEST --authorization auth.json --format slim --run -- python3 -m unittest
corebase-devflow task authorize --work-id FEAT-001 --task-id T001 --skill devflow-quality-verify --actor Reviewer --note "Independent review"
# Use the returned authorization_path instead of auth.json.
corebase-devflow task verify T001 --work-id FEAT-001 --from-report --result passed --evidence evidence/CHECK.log --expected DIGEST --authorization auth.json
corebase-devflow quality init --stack python
corebase-devflow okf validate --include-work
corebase-devflow okf export --output dist/okf-bundle --license Apache-2.0
corebase-devflow doctor --fix-safe
```

## Maintainer commands

Maintainer tools stay in the source kit (`tools/install_skills.py`, `tools/assess_quality.py`, `tools/skill_evaluation.py`, `tools/run_skill_evals.py`, `tools/evaluate_pilot.py`) and run on plain Python 3.9+:

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 tools/assess_quality.py --prompt-layout devflow-engineering-specify
python3 tools/assess_quality.py --benchmark-transport --repeats 5
python3 tools/assess_quality.py --benchmark-feature --host codex
python3 tools/run_skill_evals.py --mode dry-run
python3 tools/evaluate_pilot.py --dry-run
python3 -m unittest discover -s tests -v
```

### Delivery diagnostics and migration

`check --work-id ID --trace` returns task-level ACs, planned tests, changed files, checks, current verification state and archived report links. These are declared links, not proof of semantic coverage. `task next` keeps execution `status` and adds `delivery_status`, `verification_states`, `action_task_id`, `reason` and `recommended_next_manual_skill`. `workflow next` and `workflow status` use the same task projection after prerequisite stages.

Existing supported ledgers need no conversion. Update callers to name authorization scope, supply explicit report outcomes, and regenerate rework permission for the current task. See [task workflow](../../shared/policies/task-workflow.md) for report columns and recovery.

## Knowledge and recovery

`check --docs --knowledge-map [--scope-path PATH]` returns `knowledge_map.documents`, directed `edges` and `standards`. Repeat scope paths to select the union of applicable standards; this does not filter document checks. Slim format summarizes counts, selected standards and findings. Use JSON for edges. Do not combine with `--work-id`. Ordinary document checks remain unchanged.

Local `sources` entries use `path` and `sha256` (including the `sha256:` prefix). String references without a digest are unverified. External URLs are not fetched. Source states: `CURRENT_AS_CHECKED`, `CHANGED`, `MISSING`, `UNKNOWN`. Simple inline Markdown links indicate presence only. Drift is advisory unless `--strict` promotes warnings. The map is not a transitive or semantic dependency analysis. Limits: 128 distinct observed sources, 512,000 bytes per source and 4,096 documents or edges per collection; oversized sources are unknown and collection overflow fails the request.

Classified runtime failures include `error_code`, `message`, `scope`, `remediation`, `retryable` and `next_skill_auto_invoked: false`. Only stale digest conflicts invite retry after reloading and reconciling state; never replay a side effect blindly. Argument-parser usage errors remain separate. Authorization, dependency, transition and rework errors require a corrected precondition, not automatic retries.

### Optional context efficiency controls

`context get` and `context assemble` accept `--budget auto|scope|engineering|evidence|deep`. Assembly accepts `--reuse-session ID` for identical selectors across skills in one uninterrupted work session. See [operation budgets and reuse](../guides/context-and-memory.md#operation-budgets-and-reuse) for scope, limits and freshness caveats.

## Adaptive and recovery commands

DevFlow uses one kit version. JSON format names and slim headers no longer have version suffixes. Update consumers that compare those strings. New task ledgers omit `schema_version`; existing supported ledgers remain readable without migration.

- `workflow inventory [--project DIR]` reports `observed` marker paths, `unknown` unsafe/unavailable paths and `not_observed` categories. This is a shallow inventory, not a command detector or approval.
- `workflow status` and `resume` use `devflow-workspace-status`. Use `applicability` instead of the former `stages` presence flags. Check `delivery_status` and blockers for verification, not file presence.
- Use `workflow resume --prompt --work-id ID` for fresh sessions. Legacy `context handoff --compact-summary` uses the same assessment and may now return 3 for unresolved approvals. Slim output shortens hashes by default; remove `--short-hash`. `--delta`, `--session-id` and `--shared-delta` are deprecated but accepted. Prefer JSON or slim (`--full-hash` if needed). Legacy skill-only delta is narrower than `--reuse-session`; do not enable cross-skill reuse without intact context.
- Optional `workflow route` returns `devflow-workflow-route`. See [workflow routing](workflow-routing.md) for new requests versus `--work-id` continuation, nullable `first_skill`, safeguards and recovery. There is no `--inspect`, assurance label, omission advice or future skill list. [Inspect sources separately](workflow-routing.md#inspect-relevant-sources).
- `workflow resume --work-id ID [--format slim]` projects a single current work item, Git revision/tree state, recorded check counts (not a fresh verdict), issues, live delta status, start receipt checks, recovery findings and ledger `expected` when available. Readiness is structural; permission is verified again at mutation. Review findings can return exit 3. If the summary exceeds 8 KiB, resume returns `REVIEW_REQUIRED` rather than clipping. Retrieve the full record with `workflow resume --work-id ID --format json`. Inspect the [recovery table](../guides/adaptive-work.md#continue-safely).

### Specification readiness and planning coverage

Run `corebase-devflow check --work-id FEAT-001 --spec` after specification and again after test planning. This opt-in extension to the existing work check reads the current skill tables. Older projects can keep the ordinary check and review links manually. To migrate, preserve existing IDs and sources and add a final **Requirement IDs** column to the AC table. Escape literal pipes as `\|`.

- In **Functional & non-functional requirements**, use unique `REQ-*` or `NFR-*` IDs, behavior, priority and source. In **Acceptance criteria**, provide unique `AC-*` IDs, scenario, boundary, verification method and comma- or space-separated local requirement IDs. Every requirement needs a criterion. Missing boundary details warn; `--strict` escalates all warnings, including absent later stages.
- In **Risks, assumptions and blockers**, name the owner. Anything other than `RESOLVED`, `MITIGATED` or `ACCEPTED` requires review. These labels do not grant authorization.
- Once `test-specification.md` exists, each criterion needs a `TEST-*` row with action and expected result in **Acceptance criteria coverage** or **Negative and boundary scenarios**. A prose reference is insufficient. Before that, no planned coverage is implied. Use `--trace` for recorded task and evidence links.

Blocking findings return exit 3. A structural pass does not establish business correctness, source authenticity, independent tests or approval.

### Conditional design and delivery checks

`check --spec --work-id ID` uses the current requirement and design templates. Do not invent a migration or add delivery units for a trivial change.

- Every declared `NFR-*` requires a **Quality targets** row with conditions, metric, target and measurement method. The reviewer confirms units and authorized thresholds.
- **Contract changes** rows name the contract, producer, consumers, `COMPATIBLE` or `BREAKING`, one declared AC and the rollout check. Breaking changes warn. Confirm compatibility in the actual consumers; the validator cannot infer undisclosed contracts.
- **Delivery units** use unique `UNIT-*` IDs, one AC, comma-separated dependencies or `NONE`, task IDs and an integration check. The validator rejects cycles, unknown units and unlinked tasks when a ledger exists. Unit planning does not change the execution DAG.
- **Related repositories** names a repository, work ID, reviewed revision, contract and owner. Use immutable commit IDs, never credentials. Reviewers independently confirm each external revision. No remote is contacted and no cross-repo authorization is implied.

`task parallel-ready --work-id ID` lists dependency-ready pending tasks, excluding equal or nested targets shared with other candidates or active work. It conservatively folds case. Exit 3 indicates conflicts or blockers. Missing approval or interrupted writes suppress suggestions. It does not reserve files, inspect undocumented shared state or grant execution permission. Check contract, migration, generated-file and cross-work collisions separately.

`workflow status --work-id ID --format slim` shows plan approval, overlap count, eligible pending tasks and fresh passing verification across **ledger-mapped** ACs only. A criterion counts only when every linked task has fresh passing verification. Use JSON for conflict details and `workflow resume` before continuing interrupted work.

### Operational review

`check --release R1-books` reads `artifacts/releases/R1-books/release-readiness.md` under the configured artifacts root. Fill the **Operational evidence** table with owners, evidence references and observed outcomes for deployment rehearsal, rollback, migration, monitoring, alerting, support, security and smoke tests. After separately authorized deployment, add `--post-release` to require the deployed revision, observed behavior, incidents and knowledge reconciliation. Only migration and incidents permit `NOT_APPLICABLE` with a reason. The check examines declarations, not evidence contents. Exit 3 means missing or unresolved evidence. It never deploys, changes release state or grants sign-off.

## Engineering status

`check --work-id ID --spec` includes `specification` for resolved work: requirement IDs, uncovered requirements, open decisions, plan presence and criterion-to-requirement/test links. Only structurally valid test rows contribute links. Semantic review stays `NOT_EVALUATED`.

`workflow status --work-id ID --engineering [--release FOLDER] [--format slim]` joins this map with ledger state in `items[0].engineering`. Without the flag, standard status is unchanged. The release argument selects a single directory under the configured releases root; it does not establish that this work belongs to that release.

- `planned` counts declared criteria with a planned test, not executed tests. `verification` groups all declared criteria. Failed takes precedence over stale, then blocked, then not run. A pass requires all linked tasks to have fresh passing verification. No tasks means unmapped. Undeclared ledger IDs are reported separately.
- `project_knowledge` lists repository-wide changed sources and diagnostics. No observed links is not proof of freshness. `release` is a structural pre-release check only; use `check --release FOLDER --post-release` for subsequent observations.
- Exit 3 signals review of blocking findings, conflicting ledger references, existing blockers, verification issues, uncovered task mappings in an existing ledger or release gaps. Read `next_action` and inspect all findings before continuing. Exit 0 is not acceptance or permission to deploy. Invalid inputs return an error. No task, approval or evidence is written.
