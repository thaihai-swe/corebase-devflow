# Feature specification — quality checklist

- [ ] Request source is current.
- [ ] Actors, scope, contracts, errors, and invariants are explicit.
- [ ] FR, NFR, and acceptance IDs are stable.
- [ ] Acceptance criteria have observable results.
- [ ] Proposals and unresolved decisions are visible.
- [ ] Output ownership, source references, blockers, and the next handoff are explicit.

## Shared checks
- [ ] Mandatory context sources inspected with their known revisions; stale or missing inputs identified.
- [ ] Existing IDs, artifact owners and project conventions preserved.
- [ ] Exact output path, review state, evidence status, impacted dependents and next-owner handoff recorded.
- [ ] Claims of execution, approvals and closure supported by independent evidence or marked NOT_RUN/NOT_APPROVED.
- [ ] This skill was explicitly invoked by the user; no subsequent skill was started.
- [ ] Required inputs in `references/contract.json` resolved or blocked; conditional applicability evaluated and missing applicable inputs reported.
- [ ] On-demand context was read only for relevant dependencies, with source lineage, observed/intended conflicts and working-tree uncertainty recorded where applicable.
- [ ] Stage-owned output includes enough source and status information for resumption; the compact handoff only suggests the next manually invoked skill.
