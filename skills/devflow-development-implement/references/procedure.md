# devflow-development-implement — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-development-implement`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

Resolve task and test-strategy roles from authoritative scoped decisions, including existing accepted project records. Require design decisions only when material interface, data, architecture or security constraints apply. Small fixes may use a bounded task decision and existing regression criteria; do not invent separate task, design or test documents merely to satisfy file names. Never skip necessary acceptance, security or actual evidence checks.

1. Verify explicit user authorization, selected task scope, source revision and applicable design, planned tests and security constraints.
2. Inspect only targeted code, related symbols and tests using bounded context; record existing behavior and examples before editing.
3. Establish failing reproduction when fixing a bug, or planned positive and negative assertions for new behavior; distinguish test commands from completed runs.
4. Implement the smallest coherent task change within permitted paths and maintain API and data compatibility outside the approved change.
5. Execute authorized tests and static checks, recording exact commands, exit codes, environment, repository dirty state and stable evidence locations.
6. Review diff for unintended changes, security issues, architecture conflicts and requirement coverage. When contract conflicts appear, report a blocker rather than redefine requirements.
7. Record completed/pending tasks, change paths, revisions and unresolved failures in the implementation record for a later manual verification invocation.

- When available, compare explicitly selected baseline and scoped context records with `corebase-devflow assurance metrics --selection FILE --baseline FILE`. Do not call byte savings model token savings; preserve required sources and test correctness.

## Decision rules and boundaries

- Do not perform unrelated refactors, invent test results or auto-invoke verification.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/implementation-record.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
