# devflow-development-tasks — engineering procedure

## Required context and entry

Resume from the existing plan if present.

## Work method

1. Resolve accepted ACs, requirements, applicable design and test strategy. Reuse authoritative scoped small-fix decisions without extra files.
2. Plan testable vertical slices, not layers. Give each a bounded objective and stable ID (`T001`, …).
3. Set `objective`, `ac`, `tests`, `depends_on`, `targets`, `preserve`, `exclude`, `completion` and `stop_conditions`. Link AC/test IDs; use `null` for missing optional sources.
4. Prove the riskiest integration early with a thin end-to-end slice. Use `depends_on` only for mandatory predecessors. Name the observable contract each supplies and check for cycles.
5. Split implementation, migration, regression and integration checks when evidence differs. Block unapproved scope.
6. Validate with `corebase-devflow task validate --work-id ID`. For authorized ledger changes use `task revise --proposal FILE --expected DIGEST --authorization FILE`.
7. Keep `plan.approval` at `NOT_APPROVED`. Summarize; seek explicit chat approval at implementation invocation, not manual CLI commands.

Respect delivery dependencies and shared contracts. Refer missing task links to the design owner. `task parallel-ready --work-id ID` checks overlap, not permission.

## Decision rules and boundaries

- Never edit design, infer approval or include unrelated cleanup/refactors in `targets`.

## Output and handoff

Handoff: task, prerequisites. `context handoff --create --validate --work-id ID --skill devflow-development-tasks`.

## Acceptance checklist

- [ ] JSON passes `task validate`; unique IDs, acyclic graph.
- [ ] Each task covers scope, AC/test IDs, paths, exclusions, preservation, completion evidence and stop conditions.
- [ ] Missing prerequisites and unapproved changes blocked; no implicit approval.
- [ ] Plan revisions preserve execution/verification history.
