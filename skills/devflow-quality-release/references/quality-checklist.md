# devflow-quality-release — quality checklist

## Stage-specific acceptance

- [ ] Release scope includes exact independent work IDs, canonical paths and current verification reports; no milestone prerequisite imposed.
- [ ] Cross-work integration tests and acceptance gates checked with actual source-backed evidence.
- [ ] Primary report is `artifacts/releases/{release-id-and-name}/release-readiness.md`.
- [ ] Milestone closure applicability is recorded. Only applicable named closure assessments produce a separate `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` evidence/update, with plan, work allocation and integration gates checked.
- [ ] Release readiness, milestone closure recommendation and authorized decisions remain separate.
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
