# Acceptance review — procedure

## Work method

1. Start with the current specification, design, test specification, task plan, and implementation record.
2. Inspect the code change and actual execution records. Check commands, input inventories, source digests, and execution run IDs.
3. Evaluate each acceptance criterion against observed behavior. Record PASS, FAIL, BLOCKED, or NOT_RUN without inferring success from a document.
4. Review security, integration, regression, compatibility, and unresolved deviations at the selected scope.
5. Run coverage and record advisory gaps. Missing links do not independently change the acceptance gate.
6. Write the verification report, including evaluated environment, current evidence, unresolved risks, and review recommendation.
7. Register the report and exit READY. Then run gate; acceptance is a separate operation and requires every strict stage and review.
8. If checks or reviews are stale, record the blocker and require revalidation. Never grant host authorization or authenticate a reviewer through this report.

## Output contract

Use this skill's template. The runtime validates required headings, artifact ownership, and handoff. It does not assess engineering quality. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.
