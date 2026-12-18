# devflow-engineering-tests — engineering procedure

## Required context and entry

Use the skill entry once.

## Work method

1. Enumerate all in-scope `AC-*` IDs and applicable design decisions; separate externally observable behavior from internal invariants.
2. Design positive, negative, boundary, authorization/security, recovery, and (when stateful/concurrent) idempotency/concurrency scenarios (`TEST-001`, ...); document explicit reasons for any omitted category.
3. For each scenario specify setup/fixtures, exact input/action, deterministic expected oracle, cleanup, and environment dependencies.
4. **Anti-mock & independent oracles:** Test through public seams with real fixtures; never mock the unit under test, assert private call counts, or copy current implementation output as expected results. Ensure each oracle would fail if target behavior broke (no tautological or `not None`-only assertions); for regressions, plan a failing test before the fix when practical.
5. Map every `TEST-*` to ACs; block uncovered or ambiguous ACs. Predict a realistic defect per critical rule and the assertion that catches it. For public interfaces include an old consumer; for migrations, old data and recovery. For UI, check visible state and persistence after reload via project tools.
6. Classify unit, integration, contract, E2E, and NFR checks with exact commands when known (else `NOT_SPECIFIED`); mark all planned scenarios `NOT_RUN`.

## Decision rules and boundaries

- Never mark a planned test `PASS` or imply execution occurred. Never prescribe weakening, skipping, or deleting existing tests to obtain a pass; surface conflicts for review.

Example:
- Good: `TEST-002 (AC-001): Given expired token t_exp, POST /tokens -> HTTP 401, body.code == "TOKEN_EXPIRED", session table unchanged. Status: NOT_RUN.`
- Bad: `TEST-002: Run login test and check it does not crash. Status: PASS.`

## Output and handoff

Populate `templates/test-specification.md` at `artifacts/work/{work-id-and-name}/test-specification.md`. For current work tables, run `check --work-id ID --spec` after filling AC links and independent oracles. Review legacy layouts. Handoff: AC links, gaps. `context handoff --create --validate --format slim --work-id ID --skill devflow-engineering-tests`; suggest `devflow-development-tasks`.

## Acceptance checklist

- [ ] Every applicable `AC-*` maps to at least one `TEST-*` scenario or a documented gap.
- [ ] Scenarios define setup, action, independent expected oracle, and cleanup.
- [ ] Negative, boundary, security, and recovery applicability evaluated explicitly.
- [ ] All planned scenarios remain `NOT_RUN`; no tests weakened/skipped; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
