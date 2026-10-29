# Implementation execution — quality checklist

- [ ] Changes stay within the selected task.
- [ ] Current code, tests, and configuration are declared check inputs.
- [ ] Actual commands, environments, evidence references, and outcomes are recorded.
- [ ] Failures and contract conflicts are visible.
- [ ] The record names completed work and the next action.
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
