# Diagram: context-evidence-flow (manual progressive context)

```mermaid
flowchart TD
  User[User invokes selected skill] --> Bootstrap[Bootstrap project rules and selected contract]
  Bootstrap --> Required[Resolve mandatory and applicable conditional sources]
  Required --> Present{Available and unambiguous?}
  Present -->|No| Blocker[Report BLOCKED or UNKNOWN with missing IDs]
  Present -->|Yes| Inspect[Inspect precise source sections and scoped code]
  Inspect --> More{Material unknowns or conflicts?}
  More -->|Yes| Expand[Expand context only for named dependency]
  Expand --> Reconcile[Reconcile trust authority revision and working-tree state]
  More -->|No| Reconcile
  Reconcile --> Produce[Write selected skill-owned artifact]
  Blocker --> Handoff[Concise continuity and next suggested manual skill]
  Produce --> Handoff
  Handoff --> User
```
