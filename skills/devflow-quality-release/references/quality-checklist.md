# devflow-quality-release — quality checklist

## Stage-specific acceptance

- [ ] Complete feature allocation and every feature verification report examined against the milestone plan.
- [ ] Cross-feature integration tests and acceptance gates checked with actual source-backed evidence.
- [ ] Milestone verification stored only in `milestones/{milestone-id-and-name}/milestone-verification.md`.
- [ ] Release recommendation is distinct from authorized approval, and missing tests never mean PASS.

- [ ] Readiness includes cross-feature integration, migration and rollback evidence.
- [ ] Release candidate revision, environment and included work scope are explicit.
- [ ] Unrun checks and unapproved risks remain visible.
- [ ] Advisory recommendation and actual approval are separated.
- [ ] No unrelated system-maintenance skill is auto-suggested.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
