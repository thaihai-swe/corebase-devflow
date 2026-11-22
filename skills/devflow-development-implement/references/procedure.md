# devflow-development-implement — engineering procedure

## Required context and entry

Apply the selected skill’s entry/context rules in `SKILL.md` before the work method. Preserve established IDs, ownership and accepted decisions.

## Work method

Resolve task and test-strategy roles from authoritative scoped decisions, including existing accepted project records. Require design decisions only when material interface, data, architecture or security constraints apply. Small fixes may use a bounded task decision and existing regression criteria; do not invent separate task, design or test documents merely to satisfy file names. Never skip necessary acceptance, security or actual evidence checks.

1. Verify explicit user authorization, objective and AC, intended paths and exclusions, source revision, governing decisions, planned validation and stop conditions. Resolve gaps before editing; use the existing task decision or plan, not a mandatory new file.
2. Inspect targeted code, related symbols and tests with bounded context. Record the baseline behavior, relevant existing changes and test evidence before editing.
3. For a regression, add or run a focused test that fails for the reported reason before the fix when practical; record why if not. Define expected outcomes independently of implementation, with meaningful positive and negative assertions as applicable. Do not weaken, remove or skip tests to make a change pass.
4. Edit the smallest coherent change within authorized paths. Preserve specified behavior, API and data compatibility outside the approved change.
5. Run authorized focused tests and applicable broader checks. Record exact commands, exit codes, environment, repository dirty state and stable evidence locations; distinguish planned from completed runs.
6. Diagnose failures from actual output. Correct the cause within authorized scope and rerun affected checks; repeat this bounded edit-test-diagnose-correct loop until the criteria pass or a stop condition applies. Do not conceal failures or repeat an unchanged failing approach indefinitely.
7. Review the final diff against scope, baseline, AC, security, architecture and preservation requirements. Stop and escalate if resolution requires scope expansion or security, data or permission changes not authorized by the user, or if a contract conflict remains; do not redefine requirements or infer permission.
8. Record completed/pending tasks, change paths, revisions and unresolved failures in the selected task execution fields for a later manual verification invocation.

- When available, compare explicitly selected baseline and scoped context records with `corebase-devflow assurance metrics --selection FILE --baseline FILE`. Do not call byte savings model token savings; preserve required sources and test correctness.

If project quality gates are configured, inspect their applicable results using `quality evaluate`; missing or stale required evidence blocks a supported PASS. Gate execution needs explicit host authorization and the existing task authorization receipt. Use read-only `impact analyze` when changed sources require dependency review. Findings do not authorize scope changes or another skill. See `.corebase-devflow/shared/quality-gates.md` and `.corebase-devflow/shared/change-impact-rules.md`.

## Documentation ownership and applicability

Select applicable project standards and referenced design sections through docs/README.md or project-profile.md when routing is needed. An unused starter is not a confirmed constraint; unresolved required information blocks reliance on it. Record changes and evidence in existing canonical task fields without rewriting project-wide documents outside the authorized change.

## Decision rules and boundaries

- Do not perform unrelated refactors, invent test results or auto-invoke verification.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Use `templates/execution-check.json` only for actual check receipts. Update canonical task execution fields with deterministic runtime operations. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.

## Canonical task runtime

Read `.corebase-devflow/shared/task-workflow.md` for exact commands and receipt formats. If YAML exists, use `task show ID --with-deps`; read referenced AC/test sections and detailed evidence only as needed. Check plan revision, reviewer approval, explicit user authorization, dependency readiness and blockers before `task start`. Use the current `--expected` digest on every write. On conflict, reload and reconcile; never overwrite newer updates.

Persist `in_progress` before edits. Use `task progress` for actual changed paths, `task check --receipt FILE` for exact observed commands/results, and `task finish --revision REV` only when completion evidence supports implementation. Otherwise use `task block --reason REASON`; preserve partial changes, failed checks and resumption evidence. Each blocker must identify the evidence or decision needed to resume. Rework requires explicit authorization; prior failures and verification report snapshots remain traceable. Do not modify specifications or verification fields, self-verify, or automatically invoke another skill. A passing unit test does not prove complete acceptance.

If no YAML exists and an authoritative bounded small-fix decision is valid (explicit authorization, objective and AC, paths/exclusions, planned validation, expected results and stop conditions), retain the existing lightweight workflow: source diff, actual evidence under the existing evidence destination, concise user-facing completion and independent verification report when applicable. Do not create YAML solely for ceremony or a separate implementation progress ledger.

### Engineering handoff and reuse

Follow the **Engineering handoff and context assembly** section of `.corebase-devflow/shared/workflow-and-handoffs.md` for this selected skill. Use the actual work ID and current skill name; do not load prior skill instructions.

When using `context assemble` with a structured task plan, provide the selected `--task-id` and explicit current `--objective` if needed. The projection cannot authorize implementation: review canonical plan approval and separate task authorization before any source edit.
