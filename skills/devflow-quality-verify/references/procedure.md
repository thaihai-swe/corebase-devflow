# Acceptance review — procedure

## Work method

1. Start with the current specification, design, test specification, task plan, and implementation record.
2. Inspect the code change and actual execution records. Check commands, environment, results, and the code revision or files covered by the evidence.
3. Evaluate each acceptance criterion against observed behavior. Record PASS, FAIL, BLOCKED, or NOT_RUN without inferring success from a document.
4. Review security, integration, regression, compatibility, and unresolved deviations at the selected scope.
5. Check requirement-to-test links and record gaps. Distinguish traceability review from measured test coverage.
6. Write the verification report, including evaluated environment, current evidence, unresolved risks, and review recommendation.
7. Report the artifact path and recommendation. Acceptance is a separate decision under the project's CI and review process.
8. If checks or reviews are stale, record the blocker and require revalidation. Never grant host authorization or authenticate a reviewer through this report.

## Output contract

Use this skill's template. Check required headings, artifact ownership, and handoff against the skill checklist. These checks do not establish engineering quality or approval. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.

## Evidence-oriented handoff and context review

Map all applicable ACs to actual execution evidence, check environment/revision/source freshness, identify missing or stale runs, and recommend rather than self-grant acceptance.

Report the exact work ID, canonical input paths/revisions, changed files, approval status, impacted downstream artifacts, blockers and next owner. Use `shared/context-selection.md` and `shared/workflow-and-handoffs.md`; do not assert unobserved results.
