# devflow-engineering-design — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-engineering-design`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Resolve selected specification and AC IDs with current source revision. Identify interface constraints, project conventions and relevant earlier decisions.
2. Use bounded symbol inspection for existing code/interfaces and tests where accessible; list actual signatures rather than inventing them.
3. Define component/API signatures, types, schemas, data states, error handling, invariants, and external side effects with compatibility expectations.
4. Describe normal, negative, concurrent, idempotency and recovery paths when applicable; identify trust boundaries and secrets handling.
5. Evaluate alternatives for material design choices and link unresolved system-level choices to an ADR rather than implicitly authorizing them.
6. Map each design element to AC IDs and prospective test seams; identify test fixtures and validation commands without asserting they executed.
7. Record code locations, migration/backwards-compatibility effects and unimplemented decisions for the next manually invoked test-design stage.

- Use scoped source/symbol inspection and record the source rationale. Where available, run `corebase-devflow assurance consistency --work-id WORK_ID` and investigate reported acceptance-criteria coverage gaps; do not mistake no structural findings for semantic approval.

## Documentation ownership and applicability

Read applicable code-design and engineering-conventions sections plus referenced shared component designs and ADRs. The work technical design references these canonical constraints; it does not replace the architecture overview or automatically rewrite the shared design index. Request maintainer reconciliation when shared designs change.

## Decision rules and boundaries

- Do not implement code, generate a replacement system architecture, or silently accept ambiguous behavior.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/technical-design.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
