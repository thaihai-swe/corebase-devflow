# Workflow and handoff design

**Authority:** cross-stage data flow and failure behavior. Stage selection is described in [workflow overview](../05-workflows/workflow-overview.md); canonical handoff fields are in [`shared/workflow-and-handoffs.md`](../../shared/workflow-and-handoffs.md).

Each stage is entered only through a fresh, explicit user invocation. Stage sequences are guidance, not implicit execution authorization; the selected skill must finish with its stage-owned artifact and a suggested next *manual* invocation.

## Stage contract

| Stage | Required input | Owned output | Completion criterion |
|---|---|---|---|
| Specify | User goal, authoritative sources | AC-linked feature specification | Unambiguous scope and acceptance conditions |
| Design | Accepted specification and architecture | Design decisions/interfaces | Critical alternatives and constraints addressed |
| Tests | ACs and design | Positive/negative test scenarios | Every applicable AC covered |
| Tasks | Specification, design, scenarios | Ordered tasks/dependencies | Each task points to expected evidence |
| Implement | Reviewed tasks and authorization | Code changes and execution record | Executed outputs labeled, unresolved work explicit |
| Verify | Code revision, ACs, executed checks | Verification report | Actual evidence evaluated; approval remains external |

A small bug fix may reuse existing specifications and design, but must still reproduce the failure, add a regression scenario and collect execution evidence. An architecture change reopens only impacted downstream artifacts. A milestone repeats feature-level cycles and ends with integration evidence.

## Resumption / invalidation

Project Git revision + canonical artifact provenance provide continuity, not model conversation history. If requirements or code changed, mark dependent evidence stale, inspect the diff, and restart from the earliest affected stage. The host must report missing sources, unknown approval, or unexecuted checks as blockers/NOT_RUN.
