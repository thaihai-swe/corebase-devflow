# Diagram: lifecycle-state-machine (document review states only)

These are **document review labels**, not an engine state machine. No automated transition or authorization occurs. `REVIEWED` is a document label, not release approval.

```mermaid
stateDiagram-v2
  [*] --> DRAFT
  DRAFT --> IN_REVIEW: submit for human review
  IN_REVIEW --> REVIEWED: document review completed
  IN_REVIEW --> BLOCKED: evidence or decision missing
  BLOCKED --> DRAFT: revise
  REVIEWED --> STALE: source or code changes
  STALE --> IN_REVIEW: revalidate evidence
  REVIEWED --> SUPERSEDED: replaced by new authority
```
