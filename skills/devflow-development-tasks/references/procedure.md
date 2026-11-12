# devflow-development-tasks — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-development-tasks`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

Resolve task and test-strategy roles from authoritative scoped decisions, including existing accepted project records. Require design decisions only when material interface, data, architecture or security constraints apply. Small fixes may use a bounded task decision and existing regression criteria; do not invent separate task, design or test documents merely to satisfy file names. Never skip necessary acceptance, security or actual evidence checks.

1. Resolve design and test-specification evidence, scope of change, ownership boundaries and approval status; handle small-change cases without invented documents.
2. Decompose into independently reviewable tasks with explicit result, affected modules/symbols and stable task IDs.
3. For each task list governing requirement/AC IDs, planned test IDs, required input artifacts, dependencies and completion evidence. Include a compact execution contract in the existing plan or task entry: objective and AC; intended paths, preservation and exclusions; governing context and revisions; validation and independently expected results; and stop conditions with escalation owner. Do not require a new file.
4. Prioritize prerequisite contracts and risk-bearing work before integration; avoid cycles, hidden cross-task scope and oversized tasks.
5. Separate implementation, migration, regression and integration checks when they require distinct acceptance evidence.
6. Identify unapproved scope, missing prerequisites and blockers instead of turning uncertain designs into executable work.
7. Produce an ordered task plan, with a ready/blocked state for each item and a manual implementation handoff.

## Decision rules and boundaries

- Do not create a second roadmap or implement changes while planning tasks.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/engineering-task-plan.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
