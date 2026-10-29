---
work_id: UNKNOWN
id: UNKNOWN
status: DRAFT
owner: devflow-engineering-tests
source_refs: []
depends_on: []
last_reviewed: UNKNOWN
---

# Test Specification — {{FEATURE_ID}}

Status: PLANNED — scenarios are not evidence of execution.

## Scope and source traceability
- Feature: {{FEATURE_ID}}
- Requirements and acceptance criteria: [IDs and revision]
- Design references: [paths/revisions]
- Environment, fixtures and mocks: [deterministic definitions]

## Acceptance criteria coverage
| AC ID | Scenario IDs | Coverage | Open gaps |
|---|---|---|---|
| [AC-001] | [TEST-001] | PLANNED | [none / gap] |

## Explicit test scenarios
| Test ID | Category | AC / Requirement | Preconditions and test data | Given / setup | When / action | Then / observable expected result | Execution status | Evidence reference |
|---|---|---|---|---|---|---|---|---|
| TEST-001 | Positive | AC-001 | [concrete reproducible fixture] | [known state] | [specific action] | [assertable result] | NOT_RUN | — |

Include applicable negative, boundary, failure/recovery, unauthorized/security, integration, concurrency and regression scenarios. Mark N/A with a reason rather than inventing irrelevant cases.

## Execution and evidence contract
Allowed status values: NOT_RUN, PASSED, FAILED, BLOCKED, DEFERRED. Never mark PASSED without execution evidence. Save persistent execution evidence under `artifacts/{{FEATURE_ID}}/evidence/` or link to immutable CI evidence. Reference commands, revision, execution time, result and evidence location from `verification-report.md`.

## Uncovered and untestable criteria
[Record blockers and ambiguity explicitly; do not fabricate acceptance criteria.]

## Review and handoff
- Owner skill: devflow-engineering-tests
- Approval: NOT_APPROVED
- Next: devflow-development-implement / devflow-quality-verify


## Portable handoff
- Work ID and scope: UNKNOWN
- Producing skill and artifact path: devflow-engineering-tests / UNKNOWN
- Canonical sources, IDs and evaluated revision: UNKNOWN
- Artifact state and actual approval authority: DRAFT / NOT_APPROVED
- Execution evidence status (if applicable): NOT_RUN
- Changed files and impacted downstream IDs: UNKNOWN
- Blockers, assumptions and decisions requiring review: UNKNOWN
- Next skill and required prerequisites: UNKNOWN
