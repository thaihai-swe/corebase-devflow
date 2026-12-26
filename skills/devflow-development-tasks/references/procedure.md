# devflow-development-tasks — engineering procedure

## Required context and entry

Use entry inputs.

## Work method

1. Resolve accepted ACs, requirements, design and test strategy. Reuse authoritative scoped decisions for small fixes; avoid extra files.
2. Plan independently testable vertical slices, not layer-only tasks. Give each one bounded objective and a stable ID (`T001`, …).
3. Specify `objective`, `ac`, `tests`, `depends_on`, `targets`, `preserve`, `exclude`, `completion` and `stop_conditions`. Reference AC/test IDs instead of copying text. Use `null` for unavailable optional sources.
4. Prove the riskiest integration with a thin end-to-end slice early. Use `depends_on` only when a predecessor must finish before work can start, not for preferred ordering. Check for cycles and identify the observable contract each prerequisite supplies.
5. Separate implementation, migration, regression, and integration checks when distinct acceptance evidence is needed; keep unapproved scope as explicit blockers.
6. Validate with `corebase-devflow task validate --work-id ID`. For authorized revisions to an existing ledger, use `task revise --proposal FILE --expected DIGEST --authorization FILE` while preserving execution/verification history.
7. Keep `plan.approval` at `NOT_APPROVED`. Summarize the plan; request explicit chat approval on implementation invocation, not manual CLI commands.

Respect delivery-unit dependencies and shared contracts. Return missing task links to the design owner; never edit the design. Use `task parallel-ready --work-id ID` to review target overlap, not as authority to start work.

## Decision rules and boundaries

- Do not create a second roadmap, edit code while planning, bundle unrelated cleanup/refactors into task `targets`, reset unrelated execution/verification fields, or infer approval.

## Output and handoff

Complete the ledger. Handoff: task, prerequisites. `context handoff --create --validate --work-id ID --skill devflow-development-tasks`.

## Acceptance checklist

- [ ] Task ledger JSON validates via `task validate`; task IDs are unique and dependencies are acyclic.
- [ ] Each task defines objective/AC, test IDs, target paths, preservation/exclusions, completion evidence, and stop conditions.
- [ ] Unapproved design changes and missing preconditions remain visible; approval is `NOT_APPROVED` until explicitly approved.
- [ ] Plan revisions preserve execution/verification history.
