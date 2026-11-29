# Canonical task workflow

CoreBase DevFlow stores structured work execution state in one canonical JSON task ledger: `artifacts/work/{work-id-and-name}/implementation-tasks.json` (schema version `"2"`). Existing schema-v2 `implementation-tasks.json` files remain readable via the built-in pure-stdlib closed YAML reader; new plans use JSON. No third-party dependencies are required.

## Ownership and lifecycle

Three skills share `implementation-tasks.json` through strict field ownership enforced by the runtime:

1. **`devflow-development-tasks`** owns `plan` metadata and `tasks[].spec` (`objective`, `ac`, `tests`, `depends_on`, `targets`, `preserve`, `exclude`, `completion`, `stop_conditions`). `plan.approval` starts `NOT_APPROVED`.
2. **`devflow-development-implement`** owns only `tasks[].execution` (`status`: `pending | in_progress | implemented | blocked`, `changed_files`, `checks`, `blockers`, `revision`).
3. **`devflow-quality-verify`** owns only `tasks[].verification` (`status`: `not_run | passed | failed | blocked | stale`, `report`, `revision`, `evaluator`, `report_sha256`).

- `implemented` never means `verified`; `passed` never grants human release approval.
- Every mutating command requires `--expected DIGEST` (optimistic concurrency). On mismatch, the runtime rejects the write and returns the current digest plus a conflict summary of changed tasks.
- Verification freshness compares recorded revision and evidence/report SHA-256 digests against live files, returning exact `stale_reasons` (`path`, `reason`) when any input drifts.

## Runtime commands

All commands run via `corebase-devflow task <op> --project . --work-id ID`:

| Operation | Purpose & key flags |
|---|---|
| `validate` | Validate schema v2, unique IDs, acyclic dependencies, and freshness |
| `list` | List all tasks with compact status summary |
| `show` | Project one task (`T001 [--with-deps]`) with current digest and `stale_reasons` |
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
- For small bounded fixes without a structured multi-task plan, retain the lightweight workflow (requirements + stage omission + observed evidence + verification report) without creating a task ledger solely for ceremony.
