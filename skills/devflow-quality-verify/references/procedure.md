# devflow-quality-verify — engineering procedure

## Required context and entry

Entry: `--check`; with ledger add `--task-id T001` (if unknown: `task list --work-id ID --verification-pending`). Otherwise bind code and evidence. Challenge each AC independently: check negative cases, retries, rollback and side effects, including zero-value writes.

## Work method

1. Use `workflow status --work-id ID --engineering` to identify gaps, not as independent evidence.
   **Fresh-context bias guard:** Use a fresh authorized session, contract and diff, not author conclusions. Apply `.corebase-devflow/shared/policies/task-workflow.md` scope review.
2. **Axis 1 — Specification:** Verify accepted requirements/ACs match objective and constraints; map each AC to planned tests and observed evidence.
3. **Axis 2 — Risk-First Review:** Order: security/auth/data → constitution (`docs/engineering/conventions.md`) → edge/errors → gate-weakening/Chesterton's Fence → `quality evaluate`/`impact analyze` → style. Tag `BLOCKER|MAJOR|NIT`. Treat separately authorized external findings as advisory. Cite original evidence; never substitute a summary for checks.
4. Check commands, exits, logs and revisions for drift. Predict a defect before reading tests; test a real boundary and negative control. Flag surviving defects or missing evidence.
5. Classify every check as `PASS | FAIL | BLOCKED | NOT_RUN | DEFERRED | WAIVED` (missing waiver is never `PASS`).
6. Write `verification-report.md` FIRST (task_id, Verdict, both axes). Distinct evaluator: `task authorize --work-id ID --skill devflow-quality-verify --task-id T001 --actor NAME --note TEXT`, then `task verify T001 --work-id ID --from-report --result RESULT --evidence evidence/CHECK.log --expected DIGEST --authorization FILE`.
7. Leave human approval `NOT_APPROVED`; report SRS delta conflicts to the governing owner.

## Decision rules and boundaries

- Never edit code, self-verify, grant approval, or update the ledger before writing `verification-report.md`.
- **Red Flags (Reject):** "Infer PASS from code", "Reuse stale evidence", "Self-verify".
- Good: `TEST-001 PASS (cmd: python3 -m unittest, exit 0, rev a1b2c3, evidence: evidence/t001.log); TEST-002 NOT_RUN -> Verdict: BLOCKED.`
- Bad: `TEST-002 PASS` from code inspection without an execution receipt or revision.

## Output and handoff

Write `artifacts/work/{work-id-and-name}/verification-report.md`. No ledger: embed reviewed `workflow baseline --work-id ID --implementation PATH` block. Handoff: axes, AC gaps. `context handoff --create --validate --format slim --work-id ID --skill devflow-quality-verify`.

## Acceptance checklist

- [ ] Axis 1 (spec) and Axis 2 (engineering) assessed separately with observed evidence.
- [ ] Every `PASS` cites cmd, exit code, UTC time, env, rev, and evidence path.
- [ ] Report written before `task verify --from-report`; distinct evaluator; stale/missing never `PASS`.
- [ ] Approval stays `NOT_APPROVED`; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
