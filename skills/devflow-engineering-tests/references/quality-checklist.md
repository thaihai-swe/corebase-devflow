# devflow-engineering-tests — quality checklist

## Stage-specific acceptance

- [ ] Every applicable AC has at least one scenario or a documented gap.
- [ ] Scenarios specify setup, action, expected oracle and cleanup.
- [ ] Negative, boundary, security and recovery applicability is evaluated.
- [ ] Planned tests remain NOT_RUN and are not mistaken for actual execution.
- [ ] Expected outcomes are independent of implementation and assertions can detect the relevant defect; regression-red is planned when practical.
- [ ] No test is weakened, removed or skipped merely to obtain a pass; conflicts are visible for review.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
