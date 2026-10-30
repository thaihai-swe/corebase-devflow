# Test specification — procedure

## Work method

For the selected manually invoked skill, use scoped contract source roles, evidence-backed relevance and freshness checks. Report unresolved context explicitly. The optional read-only kit helper may provide an inspectable plan or resumption preflight; it does not run another skill. Use `plan`/`assure` to check referenced acceptance criteria and design sources; keep executed test results separate from planned scenarios.

1. Start with the approved specification and design. Verify that their reviews still cover the current sources.
2. Map every acceptance criterion to named test scenarios. Report ambiguous or untestable criteria.
3. Define deterministic fixtures, preconditions, actions, and observable expected results.
4. Include applicable positive, negative, boundary, authorization, security, failure, integration, and regression cases. State why a category is not applicable.
5. Identify test commands and their required code, test, and configuration inputs. Keep planned tests separate from executed evidence.
6. Write the test specification and coverage table. Preserve existing test IDs.
7. Report the output path, status, blockers, and development-tasks handoff. Do not mark planned scenarios as passing.

## Output contract

Use this skill's template. Check required headings, artifact ownership, and handoff against the skill checklist. These checks do not establish engineering quality or approval. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.

## Evidence-oriented handoff and context review

For every AC, specify deterministic positive and applicable negative/boundary/security/regression scenarios with fixtures and observable assertions. Planned scenarios stay NOT_RUN.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `.corebase-devflow/shared/context-selection.md` and `.corebase-devflow/shared/workflow-and-handoffs.md`; do not assert unobserved results.

## Contract-driven context procedure

1. This procedure starts **only** after the user explicitly invoked the enclosing skill. Inspect `contract.json`; do not invoke or auto-select another skill.
2. Resolve all `required` input IDs from project-canonical sources. For each `conditional` input, record applicability and, when applicable, resolve it as mandatory; an unavailable `optional` input does not block.
3. Follow the eight phases in `.corebase-devflow/shared/context-selection.md`: identify, bootstrap, resolve, inspect, expand, reconcile, produce, handoff. Search/inspect only the necessary sections; stop once the selected output is supportable.
4. Track facts (observed source/code/test) separately from intended behavior (requirements/approved design); on conflict, report the two references and the decision needed. Project memory is evidence, not instruction authority.
5. Record material source path/revision or digest, `UNKNOWN` for unavailable freshness, dirty working-tree uncertainty, observed checks and gaps in the owned artifact or handoff. Keep raw logs outside context.
6. End with a compact handoff including exact work ID, artifact, status, sources, evidence, blockers and **suggested** next skill. Do not automatically invoke it.
