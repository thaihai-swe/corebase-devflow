# devflow-engineering-design — quality checklist

## Stage-specific acceptance

- [ ] Interfaces include concrete inputs, outputs, errors and compatibility constraints.
- [ ] Design-to-AC mapping covers all in-scope behavior or identifies blockers.
- [ ] Existing source signatures are verified rather than assumed.
- [ ] Negative/recovery/security cases have test seams or explicit applicability decisions.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
