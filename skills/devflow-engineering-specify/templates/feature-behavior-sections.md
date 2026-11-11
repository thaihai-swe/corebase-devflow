# Feature behavior sections — editing guide (NOT a standalone output)

**Owner:** `devflow-engineering-specify`  
**Destination:** Existing `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md`  
**Status:** DRAFT  
**Approval:** NOT_APPROVED

Do not create another feature specification. Keep the feature ID, milestone allocation, scope and dependencies owned by `devflow-planning-milestone` intact. Update **only** the following sections of the existing canonical feature document, and request explicit upstream reconciliation if planning facts change.

## Behavioral specification

### Actors, contracts and observable scenarios

| Scenario ID | Preconditions | Action | Expected result | Negative/edge behavior |
|---|---|---|---|---|

### Requirement and acceptance criteria

| REQ/MR ID | AC ID | Observable, measurable assertion | Priority |
|---|---|---|---|

### Compatibility, security and nonfunctional constraints

| Constraint | Expected invariant | Planned verification |
|---|---|---|

### Brownfield change delta and approved references

| Existing behavior / ID | ADDED/MODIFIED/REMOVED/UNCHANGED | Justification | Affected test/code |
|---|---|---|---|

## Risks, assumptions and blockers

- Record unresolved questions and review status in the canonical feature.md; do not invent approvals.

## Portable handoff (next manual invocation only)

- Work ID: UNKNOWN
- Producing skill: devflow-engineering-specify
- Artifact path: `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md`
- Source revisions: UNKNOWN
- Evidence status: NOT_RUN
- Approval: NOT_APPROVED
- Suggested next manual skill: devflow-engineering-design, devflow-engineering-tests
