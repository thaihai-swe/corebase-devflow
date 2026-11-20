# devflow-development-tasks — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-development-tasks`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

Resolve task and test-strategy roles from authoritative scoped decisions, including existing accepted project records. Require design decisions only when material interface, data, architecture or security constraints apply. Small fixes may use a bounded task decision and existing regression criteria; do not invent separate task, design or test documents merely to satisfy file names. Never skip necessary acceptance, security or actual evidence checks.

1. Resolve design and test-specification evidence, scope of change, ownership boundaries and approval status; handle small-change cases without invented documents.
2. Decompose into independently reviewable tasks with explicit result, affected modules/symbols and stable task IDs.
3. For each task list governing requirement/AC IDs, planned test IDs, required input artifacts, dependencies and completion evidence. Include a compact execution contract in the existing plan or task entry: objective and AC; intended paths, preservation and exclusions; governing context and revisions; validation and independently expected results; and stop conditions with escalation owner. Do not require a new file.
4. Prioritize prerequisite contracts and risk-bearing work before integration; avoid cycles, hidden cross-task scope and oversized tasks.
5. Separate implementation, migration, regression and integration checks when they require distinct acceptance evidence.
6. Identify unapproved scope, missing prerequisites and blockers instead of turning uncertain designs into executable work.
7. Produce an ordered task plan, with separate execution and verification states for each item and a manual implementation handoff.

## Documentation ownership and applicability

Reference applicable project conventions, shared designs and work AC/test IDs in the existing task specification. Do not copy whole documentation indexes or starter guidance into tasks. implementation-tasks.yaml remains the single authoritative task-state artifact.

## Decision rules and boundaries

- Do not create a second roadmap or implement changes while planning tasks.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Create schema version "2" from `templates/implementation-tasks.yaml` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.

## Canonical task runtime

Read `.corebase-devflow/shared/task-workflow.md` for the schema, ownership and exact commands. Create `implementation-tasks.yaml` with stable IDs, bounded objectives, AC/test references, dependencies, target paths, preservation/exclusions, completion expectations and stop conditions. Use null for unavailable optional sources; never invent evidence. Validate with `corebase-devflow task validate --work-id ID`.

For authorized revisions, retrieve current data and digest, then use `task revise --proposal FILE --expected DIGEST --authorization FILE`. Preserve every existing task's execution and verification fields in the proposal. The runtime preserves task order, invalidates affected tasks and dependent assumptions, and requires renewed plan approval. Do not edit another owner's fields or reset unrelated progress. Return the canonical YAML path and current plan revision in the manual handoff.
