# Canonical task workflow

CoreBase DevFlow stores structured work execution state in one canonical JSON task ledger: `artifacts/work/{work-id-and-name}/implementation-tasks.json` (schema version `"2"`). No third-party dependencies are required.

## Ownership and lifecycle

Three skills share `implementation-tasks.json` through strict field ownership enforced by the runtime:

1. **`devflow-development-tasks`** owns `plan` metadata and `tasks[].spec` (`objective`, `ac`, `tests`, `depends_on`, `targets`, `preserve`, `exclude`, `completion`, `stop_conditions`). `plan.approval` starts `NOT_APPROVED`.
2. **`devflow-development-implement`** owns only `tasks[].execution` (`status`: `pending | in_progress | implemented | blocked`, `changed_files`, `checks`, `blockers`, `revision`).
3. **`devflow-quality-verify`** owns only `tasks[].verification` (`status`: `not_run | passed | failed | blocked | stale`, `report`, `revision`, `actor`, `report_sha256`).

- `implemented` never means `verified`; `passed` never grants human release approval.
- Every ledger mutation requires `--expected DIGEST` (optimistic concurrency). On mismatch, the runtime rejects the write and returns the current digest plus a conflict summary of changed tasks.
- Verification freshness compares recorded revision and evidence/report SHA-256 digests against live files, returning exact `stale_reasons` (`path`, `reason`) when any input drifts.

## Runtime commands

All commands run via `corebase-devflow task <op> --project . --work-id ID`:

| Operation | Purpose & key flags |
|---|---|
| `validate` | Validate schema v2, unique IDs, acyclic dependencies, and freshness |
| `list` | List all tasks with compact status summary |
| `next` | Identify the next dependency-ready task to execute |
| `graph` | Render task dependency DAG (`--format json\|ascii\|mermaid`) |
| `show` | Project one task (`T001 [--with-deps]`) with current digest and `stale_reasons` |
| `authorize` | Emit an explicit authorization receipt under `evidence/` (`--skill SKILL --task-id T001 --actor NAME --note TEXT`) |
| `approve` | Record human plan approval (`--actor NAME --note TEXT [--pr-url URL \| --git-ref REF] --expected DIGEST`) |
| `start` | Transition `pending -> in_progress` (`T001 --expected DIGEST --authorization FILE`) |
| `progress` | Record changed files (`T001 --changed-file PATH --expected DIGEST --authorization FILE`) |
| `check` | For `T001 --expected DIGEST --authorization FILE`, execute & record a real check (`--run -- <cmd>`) or ingest a JSON receipt (`--receipt FILE`) |
| `finish` | Mark task `implemented` (`T001 --revision REV --expected DIGEST --authorization FILE`) |
| `block` | Mark task `blocked` with explicit resume requirement (`--reason TEXT`) |
| `verify` | Record independent verification from report (`--from-report --result RESULT --evidence evidence/CHECK.log` or `--receipt FILE`) |
| `refresh` | Re-evaluate and persist `stale` verification states with exact `stale_reasons` |
| `revise` | Apply authorized plan revision (`--proposal FILE --expected DIGEST --authorization FILE`) while preserving execution/verification history |

## Authorization and verification guards

- `task approve` requires explicit `--actor` and `--note` (plus optional `--pr-url` or `--git-ref`) and updates `plan.approval` to `APPROVED` with provenance metadata.
- `task check --run -- <cmd>` executes the command directly (no shell string evaluation), captures exit code, UTC timestamp, git revision, stdout/stderr log under `evidence/`, and SHA-256 digest atomically.
- `task verify --from-report` parses `verification-report.md` and rejects self-verification (evaluator matching implementer), missing/unwritten reports, missing evidence paths, or revision mismatches.

## Scope review

Record the starting Git revision and working-tree changes before implementation. Before independent verification, compare the tracked diff and paths reported by `impact analyze --work-id ID --base-revision REV`, including untracked files. Where a file was already dirty, compare against its recorded starting diff or digest. Reconcile differences with task targets, exclusions, and the declared changed files. Flag generated files and concurrent or pre-existing edits separately. Preserve them and report uncertain attribution for human review.

Use a fresh reviewer session where supported. The ledger records separate actor names and their authorization and evidence references. The host and reviewers establish actual independence and control execution permissions.

Task snapshots hash files in chunks and stop at 10,000 files, 20,000 visited entries, 64 MiB per file, or 512 MiB total. Narrow targets when a limit is reached. Task runs reserve their evidence ID before execution. Use a new ID when a run already has a log, including an interrupted run.
- For small bounded fixes without a structured multi-task plan, retain the lightweight workflow (requirements + stage omission + observed evidence + verification report) without creating a task ledger solely for ceremony.

## Decision boundaries and recovery

Plan approval covers the plan, not permission to edit. Obtain separate execution and review decisions. Name each task with `--task-id`; use `--all-tasks` only for explicit whole-plan permission. Plan revision is plan-wide. Actors are recorded assertions, not authenticated identities.

Read `task next` delivery_status and action_task_id, not execution status alone. For REWORK_REQUIRED obtain a new implementation authorization with `--rework` and named tasks, then start, correct, rerun checks, finish and request independent review. Reopening archives the old checks and review. For VERIFICATION_BLOCKED resolve prerequisites, not code by default. For STALE inspect `task show` stale_reasons. Resume interrupted execution with the current digest and authorized actor; never replay a stale write.

## Verification report contract

Use one report per evaluation. Even without a ledger, closure requires a passed verdict, both axes PASS, passing test rows and passing assessment rows for every declared AC linked to those tests. With a ledger set work_id and task_id, one `Verdict: passed|failed|blocked`, and one five-cell assessment row per task AC (PASS, FAIL, BLOCKED or NOT_RUN). A pass needs both axes PASS. List comma-separated test IDs in each AC row and AC IDs in each nine-cell test row. Each planned task test must pass with observed provenance, execution revision and a work-relative path supplied via `--evidence` (repeat as needed). Use simple pipe tables without embedded pipes. Retain independent findings for failed and blocked outcomes. The report and receipt are archived before the next task replaces the working report. Old snapshots remain historical records, not new evaluations.

For runtime-run checks, `revision` is the scoped content fingerprint (`scope_sha256`), not Git HEAD. Record HEAD and dirty state separately. Never substitute a commit ID for a scoped check revision.
