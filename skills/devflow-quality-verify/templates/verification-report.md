---
type: VerificationReport
work_id: UNKNOWN
task_id: UNKNOWN
status: DRAFT
owner_skill: devflow-quality-verify
sources: []
approval: NOT_APPROVED
---

# Verification Report — [work ID]

## Verification scope
- Work ID, evaluated revision & dirty state: UNKNOWN
- Inspected diff, task IDs & governing ACs: UNKNOWN

## Executed evidence
### Test execution evidence ledger
| Test ID | AC ID | Status | Command or CI job | Exit code | UTC execution timestamp | Environment | Execution revision | Evidence path/immutable URL |
|---|---|---|---|---|---|---|---|---|

### Missing, stale, deferred and waived checks
- External findings and evidence (if applicable): NOT_APPLICABLE
| Check | Reason | Waiver authority | Status |
|---|---|---|---|

## Independent assessment
### Axis 1 — Specification correctness
| Requirement/AC ID | Expected oracle | Test IDs (comma-separated) | Result | Gap / impact |
|---|---|---|---|---|

### Axis 2 — Engineering correctness
| Invariant (architecture / security / conventions / quality gates) | Observed code or check | Evidence | Result |
|---|---|---|---|

### Gate recommendation (not human approval)
- Verdict: blocked
- Specification assessment: BLOCKED / NOT_RUN
- Engineering assessment: BLOCKED / NOT_RUN
- Authorized decision: NOT_APPROVED

## Portable handoff
- Output status: PARTIAL | Evidence status: NOT_RUN | Blockers: UNKNOWN
- Suggested next manual skill: none pending human review; release only by explicit request, rework only with authorization
