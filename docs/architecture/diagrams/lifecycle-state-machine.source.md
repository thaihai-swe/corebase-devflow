# Diagram: lifecycle-state-machine (document review states only)

These are **document review labels**, not an engine state machine. No automated transition or authorization occurs. Acceptance requires a recorded authorized decision. Legacy `REVIEWED` means review performed, not acceptance. See [state semantics](../../../shared/engineering-integrity.md#states-and-evidence); canonical task execution and verification have separate lifecycles.

```mermaid
stateDiagram-v2
  [*] --> DRAFT
  DRAFT --> IN_REVIEW: submit for human review
  IN_REVIEW --> ACCEPTED: authorized document acceptance recorded
  IN_REVIEW --> BLOCKED: evidence or decision missing
  BLOCKED --> DRAFT: revise
  ACCEPTED --> STALE: source or code changes
  STALE --> IN_REVIEW: revalidate evidence
  ACCEPTED --> SUPERSEDED: replaced by new authority
```
