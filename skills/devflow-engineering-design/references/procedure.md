# Technical design — procedure

## Work method

1. Start the invocation with the current approved specification. Check the review snapshot and relevant architecture decisions.
2. Trace existing callers, data flow, and implementation boundaries. Reuse existing interfaces before proposing new components.
3. Define interface signatures, schemas, ownership, invariants, errors, state changes, concurrency, and recovery behavior.
4. Map each design choice to requirements and acceptance criteria. Identify unit and integration test seams.
5. Compare alternatives where the choice affects compatibility, security, or architecture. Record any decision that needs an ADR.
6. List unresolved contracts and affected downstream artifacts. Route requirement conflicts back to specification.
7. Write and register the technical design. Exit READY with the engineering-tests handoff.
8. Record the design review and approval transition before test planning starts.

## Output contract

Use this skill's template. The runtime validates required headings, artifact ownership, and handoff. It does not assess engineering quality. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.
