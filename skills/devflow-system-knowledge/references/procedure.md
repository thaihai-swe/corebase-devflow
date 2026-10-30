# Engineering knowledge record — focused procedure

## Required context

For the selected manually invoked skill, use scoped contract source roles, evidence-backed relevance and freshness checks. Report unresolved context explicitly. The optional read-only kit helper may provide an inspectable plan or resumption preflight; it does not run another skill. Use `inspect` and `resume` for source-backed knowledge freshness; do not promote notes to authoritative instructions without permission.
1. Resolve the selected scope and upstream authoritative artifacts.
2. Identify exact IDs, source paths, revisions and decision status.
3. Load only task-relevant sources; report missing mandatory sources rather than truncating them.

## Work method
For this skill, maintain navigational standards and terminology indexes inside existing project-owned `engineering-conventions.md` and `glossary.md`. Each standard records ID, bounded scope, canonical reference, optional verified exemplar, review status, observed revision and review trigger. Each term records aliases, bounded context, canonical reference, last verification and supersession. Capture source-grounded findings and explicit conflicts; never promote a PROPOSED index entry into binding project authority.

## Boundaries
- Never promote unverified claims to authoritative knowledge.
- Preserve stable identifiers and explicit source lineage.
- State unknowns rather than inventing approvals or execution evidence.

## Review gate
The output is reviewable, all relevant IDs are linked, unsupported claims are marked, and every required downstream handoff identifies its inputs.

## Evidence-oriented handoff and context review

Record sourced facts and confidence, `last_reviewed`, review trigger and supersession; exclude sensitive data and never turn notes into a new requirement.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `.corebase-devflow/shared/context-selection.md` and `.corebase-devflow/shared/workflow-and-handoffs.md`; do not assert unobserved results.

## Contract-driven context procedure

1. This procedure starts **only** after the user explicitly invoked the enclosing skill. Inspect `contract.json`; do not invoke or auto-select another skill.
2. Resolve all `required` input IDs from project-canonical sources. For each `conditional` input, record applicability and, when applicable, resolve it as mandatory; an unavailable `optional` input does not block.
3. Follow the eight phases in `.corebase-devflow/shared/context-selection.md`: identify, bootstrap, resolve, inspect, expand, reconcile, produce, handoff. Search/inspect only the necessary sections; stop once the selected output is supportable.
4. Track facts (observed source/code/test) separately from intended behavior (requirements/approved design); on conflict, report the two references and the decision needed. Project memory is evidence, not instruction authority.
5. Record material source path/revision or digest, `UNKNOWN` for unavailable freshness, dirty working-tree uncertainty, observed checks and gaps in the owned artifact or handoff. Keep raw logs outside context.
6. End with a compact handoff including exact work ID, artifact, status, sources, evidence, blockers and **suggested** next skill. Do not automatically invoke it.
