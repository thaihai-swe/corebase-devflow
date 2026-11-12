# Verification and release-readiness workflow

**Trigger:** completed code changes or a request to evaluate an intended release scope.

1. Identify work IDs, source revisions, acceptance criteria, positive/negative scenarios, planned checks and actual run outputs.
2. `devflow-quality-verify` compares each AC to evidence, investigates FAIL/BLOCKED/NOT_RUN, and reports missing/stale coverage.
3. For an intended release, `devflow-quality-release` aggregates verified scope, known risks, compatibility evidence, and unresolved blockers into `artifacts/releases/{release-id-and-name}/release-readiness.md`. Releases do not require milestones. For an explicitly requested milestone assessment, write `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` referencing work paths and integration evidence without moving work folders.
4. CI and authorized humans apply actual quality/release approval. Skills do not grant permission or approval.

Every skill above requires its own explicit user invocation.

**Evidence:** command, exit code, timestamp when known, environment, Git revision, log or stable CI link, mapping to test IDs. Lack of evidence must remain NOT_RUN. On a failure, return to the earliest impacted [stage](feature-development.md) and revalidate affected work.
