# devflow-quality-verify — engineering procedure

## Required context and entry

Run `corebase-devflow context assemble --work-id ID --skill devflow-quality-verify --format slim` (auto-binds diff & execution receipts) and `corebase-devflow check --work-id ID`.

## Work method

1. **Fresh-context bias guard:** Prefer running verification in a fresh session or isolated subagent (zero implementer context). Freeze work ID, evaluated revision, dirty tree state, diff (`context get --git-diff --format slim`), and governing ACs.
2. **Axis 1 — Specification correctness:** Verify accepted requirements/ACs reflect the objective and constraints; map each AC to planned tests and observed evidence.
3. **Axis 2 — Engineering correctness:** Evaluate implementation against architecture, security, conventions, compatibility, quality gates (`quality evaluate`), and impact (`impact analyze`).
4. **Evidence quality:** Check commands, exit codes, logs, revisions, regression tests, negative/boundary cases, and independent assertions; flag weakened, missing, or stale evidence separately.
5. Classify every check as `PASS | FAIL | BLOCKED | NOT_RUN | DEFERRED | WAIVED` (missing waiver is never `PASS`).
6. Write `verification-report.md` FIRST. If a canonical task ledger exists, persist independent verification via `corebase-devflow task verify --work-id ID --task-id T001 --from-report artifacts/.../verification-report.md --evaluator NAME --expected DIGEST --authorization FILE` (or `task refresh` for stale states).
7. Leave human approval `NOT_APPROVED`; report SRS delta conflicts to the governing owner.

## Decision rules and boundaries

- Never modify application code, self-verify, grant human release approval, or update the task ledger before writing `verification-report.md`.

Example:
- Good: `TEST-001 PASS (cmd: python3 -m unittest, exit 0, rev a1b2c3, evidence: evidence/t001.log); TEST-002 NOT_RUN -> Verdict: BLOCKED.`
- Bad: Marking `TEST-002 PASS` based on reading code without an execution receipt or commit revision.

## Output and handoff

Populate `templates/verification-report.md` at `artifacts/{work-id-and-name}/verification-report.md`. Run `context handoff --create --validate --work-id ID --skill devflow-quality-verify` and suggest `devflow-quality-release` or `devflow-development-implement`.

## Acceptance checklist

- [ ] Axis 1 (specification) and Axis 2 (engineering) assessed separately with observed evidence.
- [ ] Every `PASS` cites command, exit code, UTC timestamp, environment, revision, and existing evidence path.
- [ ] Report written before `task verify --from-report`; evaluator differs from implementer; stale/missing checks never marked `PASS`.
- [ ] Approval remains `NOT_APPROVED`; complete Shared completion checks in `.corebase-devflow/shared/engineering-integrity.md`.
