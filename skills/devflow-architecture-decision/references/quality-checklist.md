# devflow-architecture-decision — quality checklist

## Stage-specific acceptance

- [ ] Decision question is singular and scoped.
- [ ] At least two feasible alternatives or a documented one-option constraint are evaluated.
- [ ] Consequences and reversal/migration are explicit.
- [ ] Prior accepted ADRs are preserved with supersession links, not overwritten.
- [ ] Proposal/approval state and authority are recorded accurately.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
