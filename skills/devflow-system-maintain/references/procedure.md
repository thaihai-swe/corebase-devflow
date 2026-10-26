# Harness diagnostics — focused procedure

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
