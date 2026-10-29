# Skill diagnostics — focused procedure

## Required context
1. Resolve the selected scope and upstream authoritative artifacts.
2. Identify exact IDs, source paths, revisions and decision status.
3. Load only task-relevant sources; report missing mandatory sources rather than truncating them.

## Work method
For this skill, audit skill references, contract drift, install manifest, context completeness, and regression health.

## Boundaries
- Keep maintainer actions separate from adopter project changes.
- Preserve stable identifiers and explicit source lineage.
- State unknowns rather than inventing approvals or execution evidence.

## Review gate
The output is reviewable, all relevant IDs are linked, unsupported claims are marked, and every required downstream handoff identifies its inputs.

## Evidence-oriented handoff and context review

Check skill links, documented contracts, actual package tests and host smoke evidence; do not conflate local linting with AI output correctness.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `shared/context-selection.md` and `shared/workflow-and-handoffs.md`; do not assert unobserved results.
