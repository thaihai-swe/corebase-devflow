# devflow-engineering-specify — engineering procedure

## Required context and entry

For new work, run `workflow init-work --type FEAT|BUG|EN --slug NAME` (with `--from-incident PATH` if an incident file is given); for existing work, run `context assemble --work-id ID --skill devflow-engineering-specify --format slim`.

## Work method

1. Inspect existing artifacts/IDs (`investigation.md` if present). Preserve IDs/paths; allocate unused `FEAT-001`, `BUG-001`, or `EN-001`.
2. **Socratic Gate (`grill-with-docs`):** Audit `Scope`, `Edge/Failure`, `Contracts`, `Security`, `Oracles`, and `docs/project/conventions.md` (Constitution). Ask 1 question at a time (up to 3–5) with defaults, then give 2–3 options with trade-offs; finalize when Resolved or Assumption + Owner.
3. Record objective, V1 scope vs. exclusions, dependencies, and governing requirements (`NOT_APPLICABLE` + reason if none); link parent REQ IDs without copying SRS text.
4. For brownfield work, inspect current behavior (`context get --file PATH --outline --format slim`) and record `ADDED/MODIFIED/REMOVED` deltas separately from observed facts.
5. Specify observable scenarios, interface/data contracts, edge/negative cases, security/compatibility constraints, and unique testable `AC-*` IDs.
6. If modifying a governing SRS, declare an inline delta (`workflow set-delta` + `workflow delta-preview`) without editing the canonical SRS directly.
7. For bounded work omitting design or task stages, record an explicit omission via `workflow set-omission`.
8. Verify AC testability, record risks/unknowns, leave approval `NOT_APPROVED`, and run `check --work-id ID`.

## Decision rules and boundaries

- Sole owner of `artifacts/work/{work-id-and-name}/requirements.md`. Never prescribe internal implementation details, edit milestone plans, infer approval, scaffold downstream placeholders, or write vague ACs ("works properly") when a prompt is brief—resolve or mark `BLOCKED`.

Example:
- Good: `AC-001: POST /tokens with expired refresh token returns HTTP 401 and error code TOKEN_EXPIRED without minting a session.`
- Bad: `AC-001: Auth works properly and uses Redis helper function check_token().`

## Output and handoff

Populate `templates/requirements.md` at `artifacts/work/{work-id-and-name}/requirements.md`. Run `context handoff --create --validate --work-id ID --skill devflow-engineering-specify` and suggest `devflow-engineering-design` or `devflow-engineering-tests`.

## Acceptance checklist

- [ ] Unused or preserved work ID (`FEAT|BUG|EN-NNN`); no milestone prerequisite imposed.
- [ ] Required headings present (`Work identity and scope`, `Behavioral specification`, `Risks, assumptions and blockers`, `Review and evidence status`, `Portable handoff`).
- [ ] Observable scenarios, negative/edge cases, contracts, and unique `AC-*` IDs defined.
- [ ] Parent REQ links explicit without copying SRS text; no downstream placeholders created.
- [ ] Approval/evidence state honest; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
