# devflow-development-implement — engineering procedure

## Required context and entry

Run `corebase-devflow context assemble --work-id ID --skill devflow-development-implement --format slim`. With a ledger, add `--task-id T001` and run `task show T001 --work-id ID`. For a bounded fix without a ledger, bind the scoped decision/tests and save check logs under `evidence/`.

## Work method

1. Verify scope/stop conditions. If `plan.approval != APPROVED`, ask the user to confirm in chat (unless explicit in prompt); then run `task approve` and `task authorize --skill devflow-development-implement` before `task start`. Never approve silently.
2. Inspect targeted symbols (`context get --file PATH --symbol NAME --with-imports --format slim`), verify external/installed APIs from source/manifests (never memory), and record baseline tests.
3. **Vertical-slice TDD & anti-mock:** Red-Green-Refactor slice by slice via public seams with real fixtures (never mock the SUT or assert private call counts). Skip TDD only for spikes, config, or visual tweaks (1-line reason).
4. **Bug diagnosis (`BUG-*`):** Reuse `investigation.md` if present; else reproduce → rank 2–3 hypotheses → smallest falsifying probe → regression-red test before patching.
5. Persist `in_progress` (`task start T001 --work-id ID --expected DIGEST --authorization FILE`) and apply the smallest coherent edit in scope (no abstractions <3 uses; note unrelated issues without touching).
6. Run checks via `task check T001 --work-id ID --expected DIGEST --authorization FILE --run -- <cmd>` (or `--receipt FILE`) and record files via `task progress`; do not re-run identical checks on unchanged code.
7. Fix failures in scope. After 2 failed attempts for the same reason, stop—do not guess; emit an Escalation Payload and run `task block T001 --work-id ID --reason TEXT --expected DIGEST --authorization FILE`.
8. Apply scope review in `.corebase-devflow/shared/policies/task-workflow.md` and run `quality evaluate`. Finish via `task finish T001 --work-id ID --revision REV --expected DIGEST --authorization FILE` with current evidence.

## Decision rules and boundaries

- Never edit outside authorized paths, skip TDD ("add tests later"), sneak in unrelated refactors, weaken/skip tests or gates, modify task specs/verification, self-verify, infer approval, or auto-invoke verification.

## Output and handoff

Update `tasks[].execution` if a ledger exists. Run `context handoff --create --validate --work-id ID --skill devflow-development-implement`; suggest `devflow-quality-verify` manually.

## Acceptance checklist

- [ ] Changed paths stay in authorized scope and preserve unrelated behavior.
- [ ] Executed checks record cmd, exit code, rev, env, and evidence path; no unrun check marked `PASS`.
- [ ] Baseline, regression-red evidence (when practical), and independent assertions recorded; failures stay visible.
- [ ] Only selected task execution fields mutated with `--expected` digest; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
