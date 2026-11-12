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

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
