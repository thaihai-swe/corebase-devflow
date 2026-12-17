# devflow-development-tasks — engineering procedure

## Required context and entry

Use the skill entry once.

## Work method

1. Resolve accepted requirements/ACs, applicable design decisions, and test strategy (existing authoritative scoped decisions suffice for small fixes without inventing extra files).
2. Decompose into **vertical-slice "tracer bullet" tasks** (thin end-to-end testable slices crossing layers) rather than horizontal layer-only splits (`models` / `service` / `tests`), with stable IDs (`T001`, `T002`, ...) and bounded objectives; split any task spanning multiple independent concerns.
3. For each task in `implementation-tasks.json` (schema version `"2"`), specify `objective`, `ac`, `tests`, `depends_on`, `targets`, `preserve`, `exclude`, `completion`, and `stop_conditions`. Use `null` for unavailable optional sources.
4. Order prerequisite contracts and high-risk tasks before integration; verify the dependency graph is acyclic.
5. Separate implementation, migration, regression, and integration checks when distinct acceptance evidence is needed; keep unapproved scope as explicit blockers.
6. Validate with `corebase-devflow task validate --work-id ID`. For authorized revisions to an existing ledger, use `task revise --proposal FILE --expected DIGEST --authorization FILE` while preserving execution/verification history.
7. Leave `plan.approval` as `NOT_APPROVED`. Present a concise plan summary and ask the user to review and explicitly approve it in chat when invoking `devflow-development-implement` (do not ask the user to run CLI commands manually).

Respect delivery-unit dependencies and shared contracts. Return missing task links to the design owner; never edit the design. Use `task parallel-ready --work-id ID` to review target overlap, not as authority to start work.

## Decision rules and boundaries

- Do not create a second roadmap, edit code while planning, bundle unrelated cleanup/refactors into task `targets`, reset unrelated execution/verification fields, or infer approval.

## Output and handoff

Write `artifacts/work/{work-id-and-name}/implementation-tasks.json` from `templates/implementation-tasks.json`. Handoff: task, prerequisites. `context handoff --create --validate --format slim --work-id ID --skill devflow-development-tasks`; suggest `devflow-development-implement`.

## Acceptance checklist

- [ ] Schema version `"2"` JSON validates via `task validate`; task IDs are unique and dependencies are acyclic.
- [ ] Each task defines objective/AC, test IDs, target paths, preservation/exclusions, completion evidence, and stop conditions.
- [ ] Unapproved design changes and missing preconditions remain visible; approval is `NOT_APPROVED` until explicitly approved.
- [ ] Plan revisions preserve execution/verification history; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
