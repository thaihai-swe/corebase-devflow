> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../../README.md).

# Diagram: lifecycle-state-machine

```mermaid
stateDiagram-v2
  [*] --> SELECTED
  SELECTED --> SPECIFYING
  SPECIFYING --> SPEC_REVIEW
  SPEC_REVIEW --> SPEC_APPROVED: recorded spec review
  SPEC_REVIEW --> SPECIFYING
  SPEC_APPROVED --> DESIGNING
  DESIGNING --> DESIGN_REVIEW
  DESIGN_REVIEW --> DESIGN_APPROVED: recorded design review
  DESIGN_REVIEW --> DESIGNING
  DESIGN_APPROVED --> TEST_PLANNED
  TEST_PLANNED --> TASKS_READY
  TASKS_READY --> IMPLEMENTING
  IMPLEMENTING --> VERIFYING
  VERIFYING --> ACCEPTED: gate PASS
  VERIFYING --> IMPLEMENTING
  ACCEPTED --> BLOCKED
  BLOCKED --> SPECIFYING
  note right of ACCEPTED: workflow.transition path; engine.accept also directly sets ACCEPTED after gate PASS
```
