# devflow-development-implement — engineering procedure

## Required context and entry

After interruption: `workflow resume --work-id ID`; confirm branch, actor and writes. Reload without delta. Enter with `--task-id T001`. Reuse each update’s `expected` digest. On conflict inspect `task show`; for rework or stale state apply `task-workflow.md` → `Decision boundaries and recovery`. Without ledger bind scope, decision, tests and `evidence/` logs.

## Work method

1. Confirm scope (`task-workflow.md` → `Scope review`). `task approve` only on explicit plan approval. Separately `task authorize --work-id ID --skill devflow-development-implement --task-id T001 --actor NAME --note TEXT`; add `--rework` only with explicit rework permission.
2. Inspect targeted symbols (`context get --file PATH --symbol NAME --with-imports`), verify installed APIs from source/manifests (never memory), and record baseline.
3. For `BUG-*`, check investigation, reproduce and falsify alternatives. Persist `in_progress` (`task start T001 ...`) before editing tests or implementation.
4. **Vertical-slice TDD & anti-mock:** Test one public behavior at a time. Real fixtures, no mocked SUT or private call counts. Where authorized, preserve a failing regression before fixing bugs. Confirm red for the intended reason; explain exceptions for spikes/config/visuals.
5. Make the smallest scoped edit for green, refactor and rerun affected consumers before the next behavior. No abstractions <3 uses; note unrelated issues without touching.
6. Run checks via `task check T001 --work-id ID --expected DIGEST --authorization FILE --run -- <cmd>` (or `--receipt FILE`) and record files via `task progress`; do not re-run identical checks on unchanged code.
7. Fix failures in scope. After 2 identical failures, stop—do not guess; emit an Escalation Payload and run `task block T001 --work-id ID --reason TEXT --expected DIGEST --authorization FILE`.
8. Recheck scope and run `quality evaluate`. Finish via `task finish T001 --work-id ID --revision REV --expected DIGEST --authorization FILE`.

## Decision rules and boundaries

- Never edit outside authorized paths, skip TDD ("add tests later"), add unrelated refactors, weaken/skip tests or gates, modify task specs/verification, self-verify, infer approval, or auto-invoke verification.
- **Red Flags (Reject):** "Just this once, skip tests", "Looks right without running", "Retry >2x without escalating".

## Output and handoff

Handoff: revision, run IDs. No ledger: inline only. With ledger update `tasks[].execution`; `context handoff --create --validate --work-id ID --skill devflow-development-implement`.

## Acceptance checklist

- [ ] Changed paths stay in authorized scope and preserve unrelated behavior.
- [ ] Executed checks record cmd, exit code, rev, env, and evidence path; no unrun check marked `PASS`.
- [ ] Baseline, regression-red evidence (when practical), and independent assertions recorded; failures stay visible.
- [ ] Only selected task execution fields mutated with `--expected` digest.
