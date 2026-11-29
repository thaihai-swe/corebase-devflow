# devflow-development-implement — engineering procedure

## Required context and entry

Run `corebase-devflow context assemble --work-id ID --skill devflow-development-implement --format slim`. For ledger-backed work, add `--task-id T001` and run `corebase-devflow task show T001 --work-id ID`. For a bounded fix without a ledger, bind the scoped decision and planned tests, then store check logs under `evidence/`.

## Work method

1. Verify user authorization, plan approval (`plan.approval == APPROVED`), objective/AC, intended paths/exclusions, dependencies, and stop conditions before editing. For bounded ledger-free fixes, verify the scoped decision instead of inventing a ledger.
2. Inspect targeted symbols (`context get --file PATH --symbol NAME --with-imports --format slim`) and record baseline test behavior before editing.
3. **Vertical-slice TDD & anti-mock:** Follow Red-Green-Refactor slice by slice through public seams with real fixtures (never mock the unit under test or assert private call counts). Skip TDD only for throwaway spikes, pure config, or visual layout tweaks—state why in 1 line.
4. **Bug diagnosis (`BUG-*`):** Reproduce reliably → rank 2–3 hypotheses → run smallest falsifying probe → lock in a regression-red test before patching.
5. Persist `in_progress` (`task start T001 --work-id ID --expected DIGEST --authorization FILE`) and apply the smallest coherent edit within authorized paths.
6. Capture real checks via `task check T001 --work-id ID --expected DIGEST --authorization FILE --run -- <cmd>` (or `--receipt FILE`) and record changed files via `task progress`.
7. Diagnose failures from output, fix in scope, and rerun. On upstream blockers, emit an Escalation Payload (`blocked_by_skill`, `missing_or_conflicting_artifact`, `specific_question`, `proposed_default`, `blocking_severity`) and run `task block --reason`.
8. Review final diff against scope, preservation, and `quality evaluate`. Run `task finish --revision REV` only when evidence supports completion.

## Decision rules and boundaries

- Never edit outside authorized task paths, weaken/skip tests, modify task specs/verification fields, self-verify, or auto-invoke verification.

## Output and handoff

Update `tasks[].execution` when a ledger exists. Run `context handoff --create --validate --work-id ID --skill devflow-development-implement` and suggest `devflow-quality-verify` manually.

## Acceptance checklist

- [ ] Changed paths belong strictly to authorized task scope and preserve unrelated behavior.
- [ ] Executed checks record exact command, exit code, revision, environment, and evidence path; no unrun check marked `PASS`.
- [ ] Baseline, regression-red evidence (when practical), and independent assertions recorded; failures remain visible.
- [ ] Only selected task execution fields mutated with current `--expected` digest; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
