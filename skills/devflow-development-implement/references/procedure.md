# devflow-development-implement — engineering procedure

## Required context and entry

Run `corebase-devflow context assemble --work-id ID --skill devflow-development-implement --task-id T001 --format slim` and inspect task state with `corebase-devflow task show --work-id ID --task-id T001`.

## Work method

1. Verify explicit user authorization, plan approval (`plan.approval == APPROVED`), objective/AC, intended paths/exclusions, dependencies, and stop conditions before editing. For bounded small fixes without a task ledger, verify an authoritative scoped decision instead of inventing a ledger.
2. Inspect targeted symbols (`context get --file PATH --symbol NAME --with-imports --format slim`) and record baseline test behavior before editing.
3. **Vertical-slice TDD:** Follow Red-Green-Refactor slice by slice—write a focused failing test from ACs/specs before editing, make it pass with minimal code, then refactor. Skip TDD only for trivial config/layout tweaks and state why.
4. Persist `in_progress` (`task start --work-id ID --task-id T001 --expected DIGEST --authorization FILE`) and apply the smallest coherent edit within authorized paths.
5. Capture real check execution with `task check --work-id ID --task-id T001 --expected DIGEST --run -- <cmd>` (or `--receipt FILE`) and record changed files via `task progress`.
6. Diagnose failures from actual output, fix within authorized scope, and rerun. If blocked by an upstream gap, emit a structured Escalation Payload (`blocked_by_skill`, `missing_or_conflicting_artifact`, `specific_question`, `proposed_default`, `blocking_severity`) and run `task block --reason`.
7. Review final diff against scope, preservation, and quality gates (`quality evaluate`). Run `task finish --revision REV` only when evidence supports completion.

## Decision rules and boundaries

- Never edit outside authorized task paths, weaken/skip tests for a pass, modify task specs/verification fields, self-verify, or auto-invoke verification.

Example:
- Good: `task check --run -- python3 -m unittest tests/test_auth.py` -> records exit code 0, revision, and log SHA-256.
- Bad: Editing `tests/test_auth.py` to remove a failing edge-case assertion and claiming PASS without running the command.

## Output and handoff

Update `tasks[].execution` via `corebase-devflow task` and emit `context handoff --create --validate --work-id ID --skill devflow-development-implement`. Suggest `devflow-quality-verify` manually.

## Acceptance checklist

- [ ] Changed paths belong strictly to authorized task scope and preserve unrelated behavior.
- [ ] Executed checks record exact command, exit code, revision, environment, and evidence path; no unrun check marked PASS.
- [ ] Baseline, regression-red evidence (when practical), and independent assertions recorded; failures remain visible.
- [ ] Only selected task execution fields mutated with current `--expected` digest; complete Shared completion checks in `.corebase-devflow/shared/engineering-integrity.md`.
