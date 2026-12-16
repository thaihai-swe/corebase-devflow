---
type: TechnicalDesign
work_id: UNKNOWN
status: DRAFT
owner_skill: devflow-engineering-design
sources: []
approval: NOT_APPROVED
promote_to_adr: false
---

# Technical Design — [work ID]

## Scope and constraints
- Governing requirements / ACs: UNKNOWN
- Architecture constraints / ADRs: UNKNOWN
- ADR promotion rationale (if `promote_to_adr: true`): NOT_APPLICABLE

## Design decisions
| Decision / AC ID | Choice & alternatives | Rationale | Confidence (`OBSERVED\|INFERRED\|ASSUMED\|UNKNOWN`) | Status |
|---|---|---|---|---|

## Interfaces and data flow
| Module / Symbol | Signature or contract | Preconditions / Errors | Compatibility | Evidence (`OBSERVED\|INFERRED\|ASSUMED\|UNKNOWN`) |
|---|---|---|---|---|

### Contract changes
For changed public interfaces cite the canonical schema, not a copy. For breaking changes name the transition, rollback and consumer check.

| Contract | Producer | Consumers | Compatibility | AC ID | Rollout and verification |
|---|---|---|---|---|---|

### Delivery units
Only for independently deliverable slices. Identify data ownership and an integration check. Use `UNIT-*`, `NONE` for no dependencies and `UNPLANNED` until task IDs exist. The task ledger governs execution.

| Unit ID | Responsibility and ownership | AC ID | Dependencies | Task IDs | Integration check |
|---|---|---|---|---|---|

## Verification and risks
- **Testable seams (I/O, DB, network, clock isolation):** UNKNOWN

| Case / Risk | Failure or recovery path | Test seam / Command (`NOT_RUN`) | Owner / Status |
|---|---|---|---|

## Portable handoff
- Output status: PARTIAL | Evidence status: NOT_RUN | Blockers: NONE
- Suggested next manual skill: `devflow-engineering-tests` (or `devflow-architecture-decision` if `promote_to_adr: true`)
