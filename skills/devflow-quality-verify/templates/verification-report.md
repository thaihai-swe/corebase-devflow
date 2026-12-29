---
type: VerificationReport
work_id: UNKNOWN
task_id: UNKNOWN
status: DRAFT
owner_skill: devflow-quality-verify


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

### OCR delegation review
- Applicability and rationale: UNKNOWN (code changes require delegation)
- Review status: NOT_RUN
- Mode: delegation | Comparison: workspace / range / commit
- OCR executable/version, Git version, repository and independent reviewer session: UNKNOWN
- Base/target/merge-base or commit; workspace and rule/config digests; freshness recheck: UNKNOWN
- Preview/rule commands, exit codes, UTC times, environment and raw evidence paths: UNKNOWN
- total_files: UNKNOWN | reviewed_files: UNKNOWN | skipped_files: UNKNOWN | coverage_rate: UNKNOWN

| Path | Preview status | Rule group/evidence | Reviewed or skipped | Skip reason |
|---|---|---|---|---|

| Excluded path | Preview status | Exclusion reason | Mandatory-scope disposition |
|---|---|---|---|

| Path / new-side lines | Finding / category | OCR severity | DevFlow disposition and rationale | Evidence |
|---|---|---|---|---|

- Material behavior changes (affected workflow, before/after, evidence): UNKNOWN
- Blockers / authorized waivers: UNKNOWN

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
- Pending human review; release only by explicit request, rework only with authorization.
