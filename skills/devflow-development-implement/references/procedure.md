# devflow-development-implement — engineering procedure

## Required context and entry

After interruption: `workflow resume --work-id ID --format slim`; confirm branch, actor and writes. Reload without delta. Enter once with `--task-id T001`; reuse `expected`, refresh via `task show`. Without ledger, bind scope, decision and tests; save logs in `evidence/`.

## Work method

1. Confirm scope. `task approve` only on explicit plan approval. Separately `task authorize --work-id ID --skill devflow-development-implement --task-id T001 --actor NAME --note TEXT`; add `--rework` only with explicit rework permission.
2. Inspect targeted symbols (`context get --file PATH --symbol NAME --with-imports --format slim`), verify installed APIs from source/manifests (never memory), and record baseline.
3. **Vertical-slice TDD & anti-mock:** Red-Green-Refactor slice by slice with real fixtures (never mock SUT or assert private call counts). Skip TDD only for spikes/config/visual tweaks (1-line reason).
4. **Bug diagnosis (`BUG-*`):** Reuse `investigation.md` if present; else reproduce → rank 2–3 hypotheses → smallest falsifying probe → regression-red test before patching.
5. Persist `in_progress` (`task start T001 ...`) and make the smallest scoped edit (no abstractions <3 uses; note unrelated issues without touching).
6. Run checks via `task check T001 --work-id ID --expected DIGEST --authorization FILE --run -- <cmd>` (or `--receipt FILE`) and record files via `task progress`; do not re-run identical checks on unchanged code.
7. Fix failures in scope. After 2 identical failures, stop—do not guess; emit an Escalation Payload and run `task block T001 --work-id ID --reason TEXT --expected DIGEST --authorization FILE`.
8. Apply scope review in `.corebase-devflow/shared/policies/task-workflow.md` and run `quality evaluate`. Finish via `task finish T001 --work-id ID --revision REV --expected DIGEST --authorization FILE`.

## Decision rules and boundaries

- Never edit outside authorized paths, skip TDD ("add tests later"), add unrelated refactors, weaken/skip tests or gates, modify task specs/verification, self-verify, infer approval, or auto-invoke verification.
- **Red Flags (Reject):** "Just this once, skip tests", "Looks right without running", "Retry >2x without escalating".

## Output and handoff

Handoff: revision, run IDs. No ledger: inline only. With ledger update `tasks[].execution`; `context handoff --create --validate --format slim --work-id ID --skill devflow-development-implement`; suggest `devflow-quality-verify`.

## Acceptance checklist

- [ ] Changed paths stay in authorized scope and preserve unrelated behavior.
- [ ] Executed checks record cmd, exit code, rev, env, and evidence path; no unrun check marked `PASS`.
- [ ] Baseline, regression-red evidence (when practical), and independent assertions recorded; failures stay visible.
- [ ] Only selected task execution fields mutated with `--expected` digest; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
