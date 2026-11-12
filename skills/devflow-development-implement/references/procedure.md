# devflow-development-implement — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-development-implement`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

Resolve task and test-strategy roles from authoritative scoped decisions, including existing accepted project records. Require design decisions only when material interface, data, architecture or security constraints apply. Small fixes may use a bounded task decision and existing regression criteria; do not invent separate task, design or test documents merely to satisfy file names. Never skip necessary acceptance, security or actual evidence checks.

1. Verify explicit user authorization, objective and AC, intended paths and exclusions, source revision, governing decisions, planned validation and stop conditions. Resolve gaps before editing; use the existing task decision or plan, not a mandatory new file.
2. Inspect targeted code, related symbols and tests with bounded context. Record the baseline behavior, relevant existing changes and test evidence before editing.
3. For a regression, add or run a focused test that fails for the reported reason before the fix when practical; record why if not. Define expected outcomes independently of implementation, with meaningful positive and negative assertions as applicable. Do not weaken, remove or skip tests to make a change pass.
4. Edit the smallest coherent change within authorized paths. Preserve specified behavior, API and data compatibility outside the approved change.
5. Run authorized focused tests and applicable broader checks. Record exact commands, exit codes, environment, repository dirty state and stable evidence locations; distinguish planned from completed runs.
6. Diagnose failures from actual output. Correct the cause within authorized scope and rerun affected checks; repeat this bounded edit-test-diagnose-correct loop until the criteria pass or a stop condition applies. Do not conceal failures or repeat an unchanged failing approach indefinitely.
7. Review the final diff against scope, baseline, AC, security, architecture and preservation requirements. Stop and escalate if resolution requires scope expansion or security, data or permission changes not authorized by the user, or if a contract conflict remains; do not redefine requirements or infer permission.
8. Record completed/pending tasks, change paths, revisions and unresolved failures in the implementation record for a later manual verification invocation.

- When available, compare explicitly selected baseline and scoped context records with `corebase-devflow assurance metrics --selection FILE --baseline FILE`. Do not call byte savings model token savings; preserve required sources and test correctness.

## Decision rules and boundaries

- Do not perform unrelated refactors, invent test results or auto-invoke verification.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/implementation-record.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
