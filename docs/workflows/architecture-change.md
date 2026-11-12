# Architecture change

**Trigger:** component boundary, interface, package ownership, integration approach or non-functional architecture changes.

1. `devflow-architecture-decision` records the existing decision, alternatives, proposed change, risk, owner and approval needed.
2. Inspect affected `DF-*` or adopter requirements, interface contracts, security boundaries, test plans and work items.
3. Use `devflow-architecture-design` and targeted engineering design/specification as necessary; update only affected authoritative records.
4. Regenerate or rerun impacted tests; label prior evidence stale and preserve its provenance.
5. Obtain authorized decision review and separate implementation verification.

A proposed ADR is not approved merely because a skill created it. If the deciding authority is unavailable, record BLOCKED and do not silently rewrite downstream contracts.
