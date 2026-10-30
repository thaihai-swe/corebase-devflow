# Implementation task plan — procedure

## Work method

For the selected manually invoked skill, use scoped contract source roles, evidence-backed relevance and freshness checks. Report unresolved context explicitly. The optional read-only kit helper may provide an inspectable plan or resumption preflight; it does not run another skill.

1. Start with the approved behavior and design plus the current test specification.
2. Decompose the change into bounded implementation tasks. Each task identifies requirement IDs, test IDs, target areas, and completion evidence.
3. Order tasks by explicit dependencies. Flag missing dependencies or cycles. Separate work that can proceed independently.
4. Define the expected code change, validation command, affected code and tests, and acceptance condition for each task.
5. Identify blocked tasks and decisions that need specification or design review. Do not implement while planning.
6. Write the ordered task table with the packaged template. Link tasks to requirements and tests in the document; traceability does not prove correctness.
7. Report the output path, status, blockers, and development-implement handoff.

## Output contract

Use this skill's template. Check required headings, artifact ownership, and handoff against the skill checklist. These checks do not establish engineering quality or approval. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.

## Evidence-oriented handoff and context review

Make tasks ordered, bounded and each linked to specific requirement/AC, relevant test scenario, implementation boundary and explicit done condition.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `.corebase-devflow/shared/context-selection.md` and `.corebase-devflow/shared/workflow-and-handoffs.md`; do not assert unobserved results.

## Contract-driven context procedure

1. This procedure starts **only** after the user explicitly invoked the enclosing skill. Inspect `contract.json`; do not invoke or auto-select another skill.
2. Resolve all `required` input IDs from project-canonical sources. For each `conditional` input, record applicability and, when applicable, resolve it as mandatory; an unavailable `optional` input does not block.
3. Follow the eight phases in `.corebase-devflow/shared/context-selection.md`: identify, bootstrap, resolve, inspect, expand, reconcile, produce, handoff. Search/inspect only the necessary sections; stop once the selected output is supportable.
4. Track facts (observed source/code/test) separately from intended behavior (requirements/approved design); on conflict, report the two references and the decision needed. Project memory is evidence, not instruction authority.
5. Record material source path/revision or digest, `UNKNOWN` for unavailable freshness, dirty working-tree uncertainty, observed checks and gaps in the owned artifact or handoff. Keep raw logs outside context.
6. End with a compact handoff including exact work ID, artifact, status, sources, evidence, blockers and **suggested** next skill. Do not automatically invoke it.
