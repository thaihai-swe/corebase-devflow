# Feature specification — procedure

## Work method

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

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `shared/context-selection.md` and `shared/workflow-and-handoffs.md`; do not assert unobserved results.
