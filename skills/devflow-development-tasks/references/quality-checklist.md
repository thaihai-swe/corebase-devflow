# devflow-development-tasks — quality checklist

## Stage-specific acceptance

- [ ] Each task has an outcome, source scope, dependencies and measurable completion evidence.
- [ ] Task IDs map to applicable AC and test IDs without inventing parent milestones.
- [ ] Task dependency order is acyclic or explicitly blocked.
- [ ] Unapproved design changes and missing preconditions remain visible.
- [ ] Each task's execution contract covers objective/AC, intended paths and preservation/exclusions, governing context, validation with expected results, and stop conditions for unauthorized scope, security, data or permission changes.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
