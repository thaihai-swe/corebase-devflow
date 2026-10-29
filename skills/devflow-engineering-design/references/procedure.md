# Technical design — procedure

## Work method

1. Read the current specification, its recorded approval, and relevant architecture decisions with host tools.
2. Trace existing callers, data flow, and implementation boundaries. Reuse existing interfaces before proposing new components.
3. Define interface signatures, schemas, ownership, invariants, errors, state changes, concurrency, and recovery behavior.
4. Map each design choice to requirements and acceptance criteria. Identify unit and integration test seams.
5. Compare alternatives where the choice affects compatibility, security, or architecture. Record any decision that needs an ADR.
6. List unresolved contracts and affected downstream artifacts. Route requirement conflicts back to specification.
7. Write the technical design and report its path, status, blockers, and engineering-tests handoff.
8. Record the design review and approval transition before test planning starts.

## Output contract

Use this skill's template. Check required headings, artifact ownership, and handoff against the skill checklist. These checks do not establish engineering quality or approval. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.

## Evidence-oriented handoff and context review

Trace components, interfaces, failure behavior and NFR tradeoffs to each selected AC; flag unknown upstream decisions and impacted code.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `shared/context-selection.md` and `shared/workflow-and-handoffs.md`; do not assert unobserved results.
