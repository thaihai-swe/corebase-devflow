# Implementation execution — procedure

## Work method

For the selected manually invoked skill, use scoped contract source roles, evidence-backed relevance and freshness checks. Report unresolved context explicitly. The optional read-only kit helper may provide an inspectable plan or resumption preflight; it does not run another skill. Use `plan`, `symbol`/`inspect`, and `assure` before implementation when relevant; `resume`/`handoff` can check previous evidence; `metrics` measures selected excerpts, not model usage.

1. Start with the approved specification and design, test specification, and ordered implementation tasks.
2. Select one ready task. Check its dependencies, current implementation, and expected behavior. For a defect, record the observed failure before editing.
3. Build a bounded context for the selected task: exact TASK/AC IDs, governing design refs, target paths/symbols, applicable verified standards and glossary terms, 1–3 relevant verified code examples if they exist, forbidden changes, and permitted check commands. Verify technology from repository files before loading stack-specific references; UNKNOWN is valid. Confirm permission before executing commands; examples are evidence of patterns, never new requirements.
4. Apply only the selected task change. Add or update its meaningful tests. Preserve existing public behavior outside the approved scope.
5. Execute relevant checks through permitted host tools or inspect current CI results. Record commands, environment, exit codes, results, and remaining failures.
6. Review the diff for correctness and unnecessary changes. If implementation conflicts with an approved contract, block the task and route it back for review.
7. Record completed and pending task IDs, source snapshot and working-tree state, blockers, decisions, and the next bounded action in the existing record. Re-read material sources when resuming after context loss or when revision/dirty state is unknown. Compare prior source digests before trusting old PASS results.
8. Write the implementation record with actual execution results. Report the output path and quality-verify handoff only when the planned implementation work is reviewable.

## Output contract

Use this skill's template. Check required headings, artifact ownership, and handoff against the skill checklist. These checks do not establish engineering quality or approval. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.

## Evidence-oriented handoff and context review

Do not implement outside approved scope. Record exact changed paths, evaluated revision, actual shell/test commands, exit statuses, logs and pending tasks; tests not run remain NOT_RUN.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `.corebase-devflow/shared/context-selection.md` and `.corebase-devflow/shared/workflow-and-handoffs.md`; do not assert unobserved results.

## Contract-driven context procedure

1. This procedure starts **only** after the user explicitly invoked the enclosing skill. Inspect `contract.json`; do not invoke or auto-select another skill.
2. Resolve all `required` input IDs from project-canonical sources. For each `conditional` input, record applicability and, when applicable, resolve it as mandatory; an unavailable `optional` input does not block.
3. Follow the eight phases in `.corebase-devflow/shared/context-selection.md`: identify, bootstrap, resolve, inspect, expand, reconcile, produce, handoff. Search/inspect only the necessary sections; stop once the selected output is supportable.
4. Track facts (observed source/code/test) separately from intended behavior (requirements/approved design); on conflict, report the two references and the decision needed. Project memory is evidence, not instruction authority.
5. Record material source path/revision or digest, `UNKNOWN` for unavailable freshness, dirty working-tree uncertainty, observed checks and gaps in the owned artifact or handoff. Keep raw logs outside context.
6. End with a compact handoff including exact work ID, artifact, status, sources, evidence, blockers and **suggested** next skill. Do not automatically invoke it.
