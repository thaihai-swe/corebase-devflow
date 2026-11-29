# devflow-quality-verify — engineering procedure

## Required context and entry

Run `corebase-devflow context assemble --work-id ID --skill devflow-quality-verify --format slim --check`. For ledger-backed work, add `--task-id T001` (find candidates via `task list --work-id ID --verification-pending`). For ledger-free work, bind scoped code and evidence explicitly.

## Work method

1. **Fresh-context bias guard:** Prefer a fresh session or isolated subagent (zero implementer context). Freeze work ID, revision, dirty-tree state, diff (`context get --git-diff HEAD --format slim`), and governing ACs.
2. **Axis 1 — Specification:** Verify accepted requirements/ACs match the objective and constraints; map each AC to planned tests and observed evidence.
3. **Axis 2 — Risk-First Review:** Order: security/auth/data → contracts/invariants → edge/errors → `quality evaluate`/`impact analyze` → style. Tag `BLOCKER|MAJOR|NIT`. If `open-code-review` is enabled in `tool-providers.md`, run `providers run --provider open-code-review --action delegate-preview --work-id ID --trust-project-registry` (or `--action run`) and cite saved evidence (`DEFERRED` if optional & missing, `BLOCKED` if required).
4. **Evidence quality:** Verify commands, exit codes, logs, revisions, boundary cases, and independent assertions; flag missing or stale evidence separately.
5. Classify every check as `PASS | FAIL | BLOCKED | NOT_RUN | DEFERRED | WAIVED` (missing waiver is never `PASS`).
6. Write `verification-report.md` FIRST. If a ledger exists, confirm evaluator identity distinct from implementer, run `task authorize --skill devflow-quality-verify`, then persist via `task verify T001 --from-report --result RESULT --evidence evidence/CHECK.log --expected DIGEST --authorization FILE` (or `task refresh` for stale states).
7. Leave human approval `NOT_APPROVED`; report SRS delta conflicts to the governing owner.

## Decision rules and boundaries

- Never edit code, self-verify, grant approval, or update the ledger before writing `verification-report.md`.
- Good: `TEST-001 PASS (cmd: python3 -m unittest, exit 0, rev a1b2c3, evidence: evidence/t001.log); TEST-002 NOT_RUN -> Verdict: BLOCKED.`
- Bad: Marking `TEST-002 PASS` from code inspection without an execution receipt or revision.

## Output and handoff

Populate `templates/verification-report.md` at `artifacts/work/{work-id-and-name}/verification-report.md`. Run `context handoff --create --validate --work-id ID --skill devflow-quality-verify` and suggest `devflow-quality-release` or `devflow-development-implement`.

## Acceptance checklist

- [ ] Axis 1 (specification) and Axis 2 (engineering) assessed separately with observed evidence.
- [ ] Every `PASS` cites command, exit code, UTC timestamp, environment, revision, and evidence path.
- [ ] Report written before `task verify --from-report`; evaluator differs from implementer; stale/missing checks never `PASS`.
- [ ] Approval stays `NOT_APPROVED`; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
