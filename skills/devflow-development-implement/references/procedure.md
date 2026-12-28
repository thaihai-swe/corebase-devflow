# devflow-development-implement — engineering procedure

## Required context and entry

After interruption: `workflow resume --work-id ID`; confirm branch, actor and writes. Reload without delta. Reuse each update’s `expected` digest. For rework or stale state apply `task-workflow.md` → `Decision boundaries and recovery`. Without ledger bind scope, decision, tests and `evidence/` logs.

## Work method

1. Confirm scope (`task-workflow.md` → `Scope review`). `task approve` only on explicit plan approval. Separately `task authorize --work-id ID --skill devflow-development-implement --task-id T001 --actor NAME --note TEXT`; add `--rework` only with explicit rework permission.
2. Inspect targets (`context get --file PATH --symbol NAME --with-imports`), verify installed APIs from source/manifests and record baseline.
3. For `BUG-*`, check investigation, reproduce and falsify alternatives. Persist `in_progress` (`task start T001 ...`) before test or code edits.
4. Test one public behavior at a time with real fixtures. Never mock the subject or count private calls. Preserve an authorized failing regression before fixing bugs. Confirm red for the intended reason; explain spike/config/visual exceptions.
5. Make the smallest scoped edit for green, refactor and rerun affected consumers before the next behavior. Require three uses before abstracting. Only note unrelated issues.
6. Run `task check T001 --work-id ID --expected DIGEST --authorization FILE --run -- <cmd>` (or `--receipt FILE`); log files via `task progress`. Do not rerun identical checks on unchanged code.
7. Fix in-scope failures. After 2 identical failures, stop, emit an Escalation Payload and run `task block T001 --work-id ID --reason TEXT --expected DIGEST --authorization FILE`.
8. Recheck scope and run `quality evaluate`. Finish via `task finish T001 --work-id ID --revision REV --expected DIGEST --authorization FILE`.

## Decision rules and boundaries

- Never exceed authorized paths, defer TDD, weaken/skip tests or gates, edit task specs/verification or infer approval.

## Output and handoff

Handoff: revision, run IDs. No ledger: inline only. With ledger update `tasks[].execution`; `context handoff --create --validate --work-id ID --skill devflow-development-implement`.

## Acceptance checklist

- [ ] Scoped edits preserve unrelated behavior.
- [ ] Checks cite cmd, exit code, rev, env and evidence path. Unrun is never `PASS`.
- [ ] Baseline, red evidence when practical, independent assertions and failures recorded.
- [ ] Only selected task execution updated with `--expected` digest.
