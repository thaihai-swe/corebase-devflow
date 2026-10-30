# Feature specification — procedure

## Work method

For the selected manually invoked skill, use scoped contract source roles, evidence-backed relevance and freshness checks. Report unresolved context explicitly. The optional read-only kit helper may provide an inspectable plan or resumption preflight; it does not run another skill. Use `plan`/`assure` when reconciling requirements and existing references; do not treat structural checks as semantic conflict resolution.

1. Identify the selected work item and cite its request source. Identify actors, goals, existing behavior, and relevant parent requirements.
2. Read relevant sources with host file tools. Stop the affected scope if a required source is absent, conflicting, or known to be stale.
3. Inspect current code and contracts. Separate observed behavior, approved requirements, and proposed changes.
4. Define inputs, outputs, validation, defaults, permissions, states, invariants, failure cases, and recovery behavior.
5. Assign stable FR, NFR, and acceptance-criterion IDs. Make each criterion observable. Include measurable limits and their evidence method.
6. Record source references and unresolved decisions. Do not choose an implementation unless an approved constraint requires it.
7. Write the specification with the packaged template. Record the output path and work item. Check the artifact against the checklist before handoff.
8. Hand off to a reviewer. Record the specification review and approval transition before design starts.

## Output contract

Use this skill's template. Check required headings, artifact ownership, and handoff against the skill checklist. These checks do not establish engineering quality or approval. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.

## Evidence-oriented handoff and context review

Express observable behavior with FR/NFR and AC IDs; capture error, security, edge and backward-compatibility behavior; retain parent requirement links.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `.corebase-devflow/shared/context-selection.md` and `.corebase-devflow/shared/workflow-and-handoffs.md`; do not assert unobserved results.

## Contract-driven context procedure

1. This procedure starts **only** after the user explicitly invoked the enclosing skill. Inspect `contract.json`; do not invoke or auto-select another skill.
2. Resolve all `required` input IDs from project-canonical sources. For each `conditional` input, record applicability and, when applicable, resolve it as mandatory; an unavailable `optional` input does not block.
3. Follow the eight phases in `.corebase-devflow/shared/context-selection.md`: identify, bootstrap, resolve, inspect, expand, reconcile, produce, handoff. Search/inspect only the necessary sections; stop once the selected output is supportable.
4. Track facts (observed source/code/test) separately from intended behavior (requirements/approved design); on conflict, report the two references and the decision needed. Project memory is evidence, not instruction authority.
5. Record material source path/revision or digest, `UNKNOWN` for unavailable freshness, dirty working-tree uncertainty, observed checks and gaps in the owned artifact or handoff. Keep raw logs outside context.
6. End with a compact handoff including exact work ID, artifact, status, sources, evidence, blockers and **suggested** next skill. Do not automatically invoke it.
