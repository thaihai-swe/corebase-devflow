# devflow-development-implement — quality checklist

## Stage-specific acceptance

- [ ] Every changed source path belongs to authorized task scope.
- [ ] Actual test commands include result, environment, exit code and evidence.
- [ ] Recorded failures remain visible and no unrun test is marked PASS.
- [ ] Resumption state identifies pending work and evaluated source revision.
- [ ] Baseline, focused regression-red evidence when practical, independent expected outcomes and meaningful assertions are recorded; any unavailable evidence is explained.
- [ ] Failures were diagnosed and corrected within scope or reported as blockers; tests were not weakened, removed or skipped to obtain a pass.
- [ ] Final diff respects authorized paths, preservation and exclusions; unauthorized scope, security, data or permission changes are escalated.

## Shared integrity and review

- [ ] Complete all five “Shared completion checks” in `.corebase-devflow/shared/engineering-integrity.md` for this invocation. Retrieve that section; open other policy sections only when needed.

- [ ] Only selected task execution fields are mutated with current digest and recorded scope authorization.
- [ ] Interrupted work retains progress, checks and blockers; no separate implementation ledger is generated.
