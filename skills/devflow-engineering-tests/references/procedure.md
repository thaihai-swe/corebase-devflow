# Test specification — procedure

## Work method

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

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `shared/context-selection.md` and `shared/workflow-and-handoffs.md`; do not assert unobserved results.
