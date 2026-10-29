# Architecture decision record — focused procedure

## Required context
1. Resolve the selected scope and upstream authoritative artifacts.
2. Identify exact IDs, source paths, revisions and decision status.
3. Load only task-relevant sources; report missing mandatory sources rather than truncating them.

## Work method
For this skill, describe decision context, viable alternatives, tradeoffs, consequences, and review authority.

## Boundaries
- Do not rewrite approved ADR history in place.
- Preserve stable identifiers and explicit source lineage.
- State unknowns rather than inventing approvals or execution evidence.

## Review gate
The output is reviewable, all relevant IDs are linked, unsupported claims are marked, and every required downstream handoff identifies its inputs.

## Evidence-oriented handoff and context review

Record decision state, decision-maker, alternatives, consequences, source revision and when to revisit; never imply approval.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `shared/context-selection.md` and `shared/workflow-and-handoffs.md`; do not assert unobserved results.
