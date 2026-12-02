# devflow-quality-verify — engineering procedure

## Required context and entry

Run `corebase-devflow context assemble --work-id ID --skill devflow-quality-verify --format slim --check`. With a ledger, add `--task-id T001` (via `task list --work-id ID --verification-pending`). Without a ledger, bind scoped code and evidence.

## Work method

1. **Fresh-context bias guard:** Prefer a fresh human-authorized session using stripped `ARTIFACT + CONTRACT` + diff (without author conclusions). Freeze work ID, revision, and apply `.corebase-devflow/shared/policies/task-workflow.md` scope review.
2. **Axis 1 — Specification:** Verify accepted requirements/ACs match the objective and constraints; map each AC to planned tests and observed evidence.
3. **Axis 2 — Risk-First Review:** Order: security/auth/data → contracts/invariants → edge/errors → gate-weakening/Chesterton's Fence → `quality evaluate`/`impact analyze` → style. Tag `BLOCKER|MAJOR|NIT`. If `open-code-review` is enabled in `tool-providers.md`, run `providers run --provider open-code-review --action delegate-preview --work-id ID --trust-project-registry` (or `--action run`) and cite evidence (`DEFERRED` if optional & missing, `BLOCKED` if required).
4. **Evidence & test adequacy:** Verify commands, exit codes, logs, revisions, boundary cases, and that assertions actually test AC behavior (not mocked SUT or tautologies); flag missing/stale evidence.
5. Classify every check as `PASS | FAIL | BLOCKED | NOT_RUN | DEFERRED | WAIVED` (missing waiver is never `PASS`).
6. Write `verification-report.md` FIRST. With a ledger, confirm distinct evaluator, run `task authorize --work-id ID --skill devflow-quality-verify`, then `task verify T001 --work-id ID --from-report --result RESULT --evidence evidence/CHECK.log --expected DIGEST --authorization FILE` (or `task refresh`).
7. Leave human approval `NOT_APPROVED`; report SRS delta conflicts to the governing owner.

## Decision rules and boundaries

- Never edit code, self-verify, grant approval, or update the ledger before writing `verification-report.md`.
- Good: `TEST-001 PASS (cmd: python3 -m unittest, exit 0, rev a1b2c3, evidence: evidence/t001.log); TEST-002 NOT_RUN -> Verdict: BLOCKED.`
- Bad: Marking `TEST-002 PASS` from code inspection without an execution receipt or revision.

## Output and handoff

Populate `templates/verification-report.md` at `artifacts/work/{work-id-and-name}/verification-report.md`. Run `context handoff --create --validate --work-id ID --skill devflow-quality-verify` and suggest `devflow-quality-release` or `devflow-development-implement`.

## Acceptance checklist

- [ ] Axis 1 (spec) and Axis 2 (engineering) assessed separately with observed evidence.
- [ ] Every `PASS` cites cmd, exit code, UTC time, env, rev, and evidence path.
- [ ] Report written before `task verify --from-report`; distinct evaluator; stale/missing checks never `PASS`.
- [ ] Approval stays `NOT_APPROVED`; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
