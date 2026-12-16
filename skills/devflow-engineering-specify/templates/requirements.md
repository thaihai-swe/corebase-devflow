---
type: WorkRequirements
work_id: UNKNOWN
status: DRAFT
owner_skill: devflow-engineering-specify
sources: []
approval: NOT_APPROVED
---

# Work Requirements — [work ID and title]

## Work identity and scope
- Type: feature | defect | enabler
- Objective & outcome: UNKNOWN
- In scope / out of scope: UNKNOWN
- Dependencies & owner: UNKNOWN
- Governing project requirements (or `NOT_APPLICABLE` + reason): UNKNOWN
- Milestone allocation reference (optional, or `NOT_APPLICABLE`): UNKNOWN

## Behavioral specification
### Functional & non-functional requirements
For new work, give each requirement a `REQ-*` or `NFR-*` ID and source. Link ACs to local IDs in the final column. State measurable constraints, affected consumers and compatibility checks where relevant. Record decisions with owner and status; never invent thresholds.
| ID | Requirement / Observable behavior | Priority | Source / Parent REQ |
|---|---|---|---|

### Quality targets
For applicable performance, reliability, accessibility, privacy, recovery or cost constraints, link each NFR to an owner-sourced threshold. Keep unresolved targets blocked.

| NFR ID | Operating conditions | Metric | Target | Measurement method |
|---|---|---|---|---|

### Related repositories
Only for cross-repository changes. Record identifiers, not credentials or checkout paths. Each owner verifies their own revision independently.

| Repository | Work ID | Pinned revision | Shared contract | Owner |
|---|---|---|---|---|

### Interfaces, constraints and brownfield delta
- Affected interfaces/data/security constraints: UNKNOWN
- Observed existing behavior vs. proposed change: UNKNOWN
- Brownfield spec delta (when modifying existing behavior; declare `workflow set-delta` if updating governing SRS):
  - `ADDED`: UNKNOWN
  - `MODIFIED`: UNKNOWN
  - `REMOVED`: UNKNOWN

### Acceptance criteria
| AC ID | Scenario (Given / When / Then) | Negative / boundary rule | Verification method | Requirement IDs |
|---|---|---|---|---|

## Risks, assumptions and blockers
| Issue / Unknown | Source | Impact | Owner | Status |
|---|---|---|---|---|

## Review and evidence status
- Checks executed: NOT_RUN
- Approval decision: NOT_APPROVED

## Portable handoff
- Output status: PARTIAL | Evidence status: NOT_RUN | Blockers: NONE
- Suggested next manual skill: `devflow-engineering-design` or `devflow-engineering-tests`
