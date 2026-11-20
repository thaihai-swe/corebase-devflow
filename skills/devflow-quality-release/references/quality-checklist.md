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

- [ ] Complete all five “Shared completion checks” in `.corebase-devflow/shared/engineering-integrity.md` for this invocation. Retrieve that section; open other policy sections only when needed.
