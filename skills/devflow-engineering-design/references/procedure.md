# devflow-engineering-design — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-engineering-design`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Resolve selected specification and AC IDs with current source revision. Identify interface constraints, project conventions and relevant earlier decisions.
2. Use bounded symbol inspection for existing code/interfaces and tests where accessible; list actual signatures rather than inventing them.
3. Define component/API signatures, types, schemas, data states, error handling, invariants, and external side effects with compatibility expectations.
4. Describe normal, negative, concurrent, idempotency and recovery paths when applicable; identify trust boundaries and secrets handling.
5. Evaluate alternatives for material design choices and link unresolved system-level choices to an ADR rather than implicitly authorizing them.
6. Map each design element to AC IDs and prospective test seams; identify test fixtures and validation commands without asserting they executed.
7. Record code locations, migration/backwards-compatibility effects and unimplemented decisions for the next manually invoked test-design stage.

- Use scoped source/symbol inspection and record the source rationale. Where available, run `corebase-devflow assurance consistency --work-id WORK_ID` and investigate reported acceptance-criteria coverage gaps; do not mistake no structural findings for semantic approval.

## Decision rules and boundaries

- Do not implement code, generate a replacement system architecture, or silently accept ambiguous behavior.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/technical-design.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
