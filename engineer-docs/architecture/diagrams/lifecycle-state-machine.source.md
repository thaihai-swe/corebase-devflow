# Diagram: lifecycle-state-machine (document review states only)

These are **document review labels**, not an engine state machine. No automated transition or approval occurs.

```mermaid
stateDiagram-v2
  [*] --> DRAFT
  DRAFT --> IN_REVIEW: submit for human review
  IN_REVIEW --> APPROVED: authorized approval recorded
  IN_REVIEW --> BLOCKED: evidence or decision missing
  BLOCKED --> DRAFT: revise
  APPROVED --> STALE: source or code changes
  STALE --> IN_REVIEW: revalidate evidence
  APPROVED --> SUPERSEDED: replaced by new authority
```
