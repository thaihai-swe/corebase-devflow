# Workflow decisions and exceptional paths

| Request condition | Required minimum activity | Next step when verification fails |
|---|---|---|
| New feature | Specify standalone requirements, then applicable design/test/task/implementation/verification work based on risk | Reopen failed scenario and affected upstream contract only |
| Milestone | Milestone prerequisites → independent work cycles → integration verification | Block milestone readiness and list impacted work IDs |
| Existing code modification | Inspect existing interfaces → impact analysis → focused tests → change → regression evidence | Preserve interfaces or record authorized compatibility decision |
| Focused bug fix | Reproduce failure → linked regression test → fix → rerun affected tests | Keep defect OPEN, capture exact failing command |
| Architecture change | Architecture decision → requirement impact → affected stages → verification | Record superseded decision and blocked dependent artifacts |
| Interrupted task | Compare completed/pending task IDs, source snapshot, dirty/unknown tree and recheck state; resume incomplete owned step only after required source reinspection | Mark stale evidence and rebuild only affected links |
| Stale source evidence | Identify source revision change → impact assessment → revalidate dependent artifacts | Block claims depending on superseded source |
| Approval required | Provide evidence and request authorized reviewer; do not infer approval | Mark status AWAITING_REVIEW |

## Human review checklist
Check scope and idempotent ownership, source references, negative/error cases, source revision, test-to-AC mapping, change-impact links, evidence provenance, and rollback/recovery consequences. Condensing steps does not waive mandatory security or verification checks.

Structured task recovery preserves YAML execution checks, blockers and prior verification snapshots. Use the task runtime with a fresh expected digest; rework needs current explicit authorization. See [task recovery protocol](../../shared/task-workflow.md).
