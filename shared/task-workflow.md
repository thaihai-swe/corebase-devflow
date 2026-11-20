# Canonical task workflow

`implementation-tasks.yaml` (schema version "2") is the sole current task ledger. `verification-report.md` records independent findings, AC coverage, evidence, conclusion and risks. It is not a second implementation progress ledger. Detailed logs and immutable report snapshots belong in `evidence/`.

## Ownership and lifecycle

- `devflow-development-tasks`: work identity at creation, plan sources/revision, task IDs/titles/specifications. Revisions use `task revise`, preserve existing identities/history/order, invalidate affected tasks and dependents, and clear plan approval. Removal of historical tasks requires explicit reconciliation outside ordinary revision.
- `devflow-development-implement`: selected task execution fields only. Ordinary transitions: pending → in_progress; in_progress → implemented or blocked; blocked → in_progress. Implemented → in_progress requires recorded rework authorization. Repeated identical operations are safe where documented; conflicting run IDs fail.
- `devflow-quality-verify`: verification fields only. not_run → passed/failed/blocked after independent evaluation of implemented work. Re-evaluation may replace a conclusion with retained history. Material rework, changed plan assumptions, modified code/evidence/report/receipt invalidate prior conclusions as stale. A stale result requires renewed independent evaluation. `task refresh` persists detected stale states; read-only retrieval exposes them without writing.
- Authorized reviewer/process: approval decisions. Plans begin NOT_APPROVED. `task approve` requires a recorded reviewer decision covering every task and exact plan revision.

Implemented means execution evidence supports implementation completion. It does not mean verified. Passed verification does not mean release approval. Checks use PASS, FAIL, BLOCKED and NOT_RUN separately from lifecycle states. Missing evidence stays null with BLOCKED/NOT_RUN. Unknown source revisions stay null until resolved; never use UNKNOWN as executed evidence.

The normative field shape is [implementation-tasks.schema.json](implementation-tasks.schema.json). Runtime validation additionally checks unique IDs, dependency integrity/cycles, safe relative paths, provenance and lifecycle rules. Optional source roles may be null when not applicable. Scope targets and machine-enforced exclusions are project-relative path prefixes, without globs. Human preservation/exclusion constraints still require review. Completion expectations describe independent oracles; do not copy requirements/design prose.

## Runtime commands

Source: `./runtime/bin/corebase-devflow task ...`. Installed: `./.corebase-devflow/bin/corebase-devflow task ...`. Both default `--project` to the working directory. Use `--project PATH` when called elsewhere. All commands require `--work-id ID`. All output is compact JSON; `--human` indents it. Success exits 0, validation/conflict/I/O errors exit 1, usage errors exit 2. These utilities do not invoke skills.

```sh
corebase-devflow task show T001 --work-id FEAT-001 --with-deps
corebase-devflow task show T001 --work-id FEAT-001 --history
corebase-devflow task list --work-id FEAT-001 --status pending
corebase-devflow task list --work-id FEAT-001 --verification-pending
corebase-devflow task validate --work-id FEAT-001
corebase-devflow task approve --work-id FEAT-001 --expected DIGEST --authorization evidence/approval.json
corebase-devflow task start T001 --work-id FEAT-001 --expected DIGEST --authorization evidence/implement-auth.json
corebase-devflow task progress T001 --work-id FEAT-001 --expected DIGEST --authorization evidence/implement-auth.json --changed-file src/session.py
corebase-devflow task check T001 --work-id FEAT-001 --expected DIGEST --authorization evidence/implement-auth.json --receipt evidence/run-001.json
corebase-devflow task finish T001 --work-id FEAT-001 --expected DIGEST --authorization evidence/implement-auth.json --revision REV
corebase-devflow task block T001 --work-id FEAT-001 --expected DIGEST --authorization evidence/implement-auth.json --reason 'Required dependency unavailable; see evidence/diagnostic.log'
corebase-devflow task verify T001 --work-id FEAT-001 --expected DIGEST --authorization evidence/verify-auth.json --receipt evidence/evaluation.json
corebase-devflow task refresh --work-id FEAT-001 --expected DIGEST --authorization evidence/verify-auth.json
corebase-devflow task revise --work-id FEAT-001 --expected DIGEST --authorization evidence/planning-auth.json --proposal evidence/proposed-plan.yaml
corebase-devflow task migrate --work-id FEAT-001 --dry-run
corebase-devflow task migrate --work-id FEAT-001 --apply --reviewed-plan evidence/reviewed-migration.yaml
```

Use the `expected` SHA-256 returned by the most recent read/update. Reload after every successful update. A stale digest fails without overwriting progress. `progress` accepts repeated `--changed-file` arguments and supports deleted paths. `check` accepts a project-relative JSON receipt matching the implementation skill's execution-check template. Its `evidence` path is work-relative; its digest binds actual output. Record exact source revision (include dirty-tree digest when applicable), environment, UTC timestamp, command, exit code and result. Each attempt needs a new run ID; failures remain recorded. The latest run of each exact command at the evaluated revision supplies its current outcome. Finish requires passing checks at the selected revision; use block for missing or failed completion evidence. Zero checks are valid while pending/in progress/blocked.

## Authorization and independent evaluation records

The host or reviewer records explicit user authorization; a skill must not invent it. `--authorization` is a project-relative JSON file with this shape (illustrative only):

```json
{"work_id":"FEAT-001","plan_revision":1,"tasks":["T001"],"skill":"devflow-development-implement","operations":["start","progress","check","finish","block","rework"],"authority":"recorded user decision","actor":"implementer-session","evidence":"evidence/user-decision.txt"}
```

`evidence` is a project-relative existing record of the real decision. Approval uses skill `reviewer`, operation `approve` and all plan task IDs. Planning revision uses skill `devflow-development-tasks`, operation `revise`, tasks `["*"]`. Verification uses skill `devflow-quality-verify`, operation `verify`, selected task IDs; refresh adds `refresh` and `"*"`. Authorization must match exact plan revision. The records declare provenance; they are **not credentials**. A local CLI flag or actor string cannot establish trusted identity. The host's permission boundary, reviewer process and independent evidence review remain mandatory. No local file utility can prevent an authorized filesystem editor from forging files or reporting an incomplete diff.

Verification requires a separate authorized evaluator and a project-relative evaluation JSON receipt:

```json
{"work_id":"FEAT-001","task_id":"T001","revision":"REV","actor":"reviewer-session","independent_from":"implementer-session","result":"passed","report":"verification-report.md","report_sha256":"REPORT_SHA256","evidence":[{"path":"evidence/independent-check.log","sha256":"LOG_SHA256"}],"ac":{"AC-01":"PASS"},"findings":"Independent code and boundary checks support AC-01."}
```

Write the report and detailed evidence first. Evaluate actual code, ACs and test quality; the CLI does not perform that review. Each receipt must account for every applicable AC and bind existing nonempty evidence. A passed result additionally requires all ACs PASS, current passing execution checks, matching evaluated revision and unchanged recorded changed files. Failed and blocked conclusions retain findings and evidence. The runtime writes an immutable report snapshot before atomic YAML replacement. If that write or YAML replacement fails, no new passed state is committed. The report can remain as an uncommitted evaluation; reload and reconcile before retry. The YAML report reference identifies the exact immutable report snapshot. Changing that evaluated snapshot invalidates verification. Updating the current report for another task does not invalidate unrelated conclusions. Old report snapshots and immutable evaluation receipts remain referenced from YAML history during rework. Do not overwrite logs; changed detailed evidence invalidates its conclusion.

## Persistence and portability

The uv-managed ruamel.yaml 0.18.6 dependency preserves comments, quotes, unknown text in comments and task order. YAML aliases, anchors, custom tags and duplicate keys are rejected. First write may normalize indentation; simple state changes do not require model regeneration of the file. Limits: 2 MB task document, 100 KB JSON receipt. A persistent empty work-local lock file coordinates writers; the OS releases its lock after interruption. Optimistic content digests prevent lost updates. Atomic same-directory replacement follows flush/fsync. Uncommitted temporary files from a hard process kill are not authoritative and may be removed after confirming no active writer. This is a process-interruption protocol, not a guarantee against filesystem or hardware power-loss failures. Noncooperating concurrent external editors must be coordinated by the host; the runtime rechecks before replacement but cannot lock such editors.

Python 3.9+ is required. Dependencies are declared in `pyproject.toml` and locked in `uv.lock`; third-party source is not included in the kit. Install uv separately. Source setup is `uv sync --locked` at the kit root, creating `.venv`. Installed-project setup is `uv sync --locked --project .corebase-devflow`, creating `.corebase-devflow/.venv` without changing the application environment. Initial setup needs package access or a populated uv cache; add `--offline` to use only the cache.

Installer defaults and host mappings are unchanged. Installation copies the task package, schema/shared documentation and dependency metadata without creating an environment or installing packages. After dependency metadata changes, explicitly rerun setup. The launcher prefers its corresponding virtual environment and otherwise uses `PYTHON` or `python3`. Standard-library utilities remain available without YAML; commands needing YAML provide an actionable setup error if it is absent. Neither installation nor runtime commands invoke uv or download dependencies automatically. Generated virtual environments are excluded from Git, release archives and ownership manifests and remain after upgrades/uninstall. Host tools still own command execution and model selection.

## Lightweight work and progressive context

If canonical YAML exists, use it. Otherwise an existing valid bounded task decision can support a small fix without a new plan. Keep scope/authorization in that existing decision, actual commands and logs in the applicable evidence destination, a concise completion handoff and independent verification findings when required. Do not create a second persisted progress ledger. Existing stage applicability rules for design/test/requirements/verification remain unchanged.

`show` returns one task, sources, blockers, execution checks, verification and the concurrency digest; `--with-deps` adds direct dependency states. Follow dependency IDs only as needed. History is omitted unless requested. Retrieve referenced AC/test sections and large logs progressively. JSON retrieval is transient, never another stored task ledger. Existing assurance metrics accept host-telemetry token readings for comparable context selections. Byte reductions are not token savings; absent host telemetry, report token savings as NOT_MEASURED.

## Explicit legacy migration

Legacy `implementation-tasks.md` and `implementation-record.md` are never generated by new skills and are never deleted by migration. `task migrate --dry-run` reports source SHA-256 values, task IDs, unresolved mappings and a candidate. Known seven-column legacy task tables map stable IDs, objectives, AC/test links, target paths and dependencies. Pending/ready rows can migrate directly; execution records, nonpending states, partial/unknown evidence, verification provenance, duplicate/conflicting rows and ambiguous scope require review. Unrecognized text remains preserved in the original sources referenced by the migration block.

For unresolved mappings, save and review the candidate, map all available execution checks, blockers, revisions and verification provenance, retain original source references, and set `migration.unresolved: []` only after real review. Use null/NOT_RUN/BLOCKED for unknown evidence; do not invent approvals. Submit with `--reviewed-plan` and explicit `--apply`. The runtime validates the reviewed plan, all discovered IDs and exact source digests. It never overwrites an existing canonical file. Matching-source reruns report `already_migrated` without mutation. Changed legacy sources require reconciliation. Original approval is not automatically imported; obtain a current reviewer decision.
