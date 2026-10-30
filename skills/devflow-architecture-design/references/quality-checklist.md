# devflow-architecture-design — quality checklist

## Stage-specific acceptance

- [ ] NFRs and major components map to explicit evidence or decisions.
- [ ] Trust zones, interfaces, state/data owners and failure paths are specified.
- [ ] Consequential tradeoffs identify alternatives and unresolved decisions.
- [ ] No proposed architecture is described as approved or already implemented.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
