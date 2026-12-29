# devflow-quality-verify — engineering procedure

## Required context and entry

Unknown task: `task list --work-id ID --verification-pending`. Without ledger bind code and evidence. Challenge each AC independently: negatives, retries, rollback and side effects including zero-value writes.

## Work method

1. `workflow status --work-id ID --engineering` shows gaps, not independent evidence.
   Use a fresh authorized session, contract and diff, not author conclusions. Apply `.corebase-devflow/shared/policies/task-workflow.md` → `Scope review`. Pin base and snapshot (digest dirty files); reconcile actual vs claimed changes.
2. **Axis 1 — Specification:** Check accepted requirements against intent and constraints. Map ACs to tests and evidence paths; report discrepancies without copying logs.
3. **Axis 2 — Engineering:** Follow `ocr-delegation.md` for code; incomplete delegation blocks this axis. Justify docs-only exemptions. Review security/auth/data, `docs/engineering/conventions.md`, edge cases/errors, weakened gates and removed safeguards, `quality evaluate`/`impact analyze`, then style. Tag `BLOCKER|MAJOR|NIT`. Other authorized external findings are advisory. Cite original evidence.
4. Both axes: match commands, exits, logs and revisions to snapshot. Predict a defect before reading tests. Probe a real boundary and negative control; flag surviving defects and gaps.
5. Classify every check as `PASS | FAIL | BLOCKED | NOT_RUN | DEFERRED | WAIVED` (missing waiver is never `PASS`).
6. Write `verification-report.md` first (`task-workflow.md` → `Verification report contract` for row and revision rules). Distinct evaluator: `task authorize --work-id ID --skill devflow-quality-verify --task-id T001 --actor NAME --note TEXT`, then `task verify T001 --work-id ID --from-report --result RESULT --evidence evidence/CHECK.log --expected DIGEST --authorization FILE`.
7. Leave human approval `NOT_APPROVED`; report SRS delta conflicts to the governing owner.

## Decision rules and boundaries

- Never grant approval, reuse stale evidence or infer `PASS` from source alone. Report before ledger updates.

## Output and handoff

No ledger: embed reviewed `workflow baseline --work-id ID --implementation PATH` block. Handoff: axes, AC gaps. `context handoff --create --validate --work-id ID --skill devflow-quality-verify`.

## Acceptance checklist

- [ ] Separate evidence per axis; reconcile OCR entries, rules, exclusions and snapshot.
- [ ] Every `PASS` cites cmd, exit code, UTC time, env, rev, and evidence path.
- [ ] Report before `task verify --from-report`; distinct evaluator; stale/missing never `PASS`.
- [ ] Approval stays `NOT_APPROVED`.
