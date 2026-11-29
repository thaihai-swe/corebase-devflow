# devflow-engineering-specify — engineering procedure

## Required context and entry

Run `corebase-devflow workflow init-work --type FEAT|BUG|EN --slug NAME` for new work, or `corebase-devflow context assemble --work-id ID --skill devflow-engineering-specify --format slim` for existing work. No milestone or roadmap prerequisite applies.

## Work method

1. Inspect existing artifacts/IDs. Preserve existing IDs and paths; allocate an unused `FEAT-001`, `BUG-001`, or `EN-001` for new work.
2. **Ambiguity Gate (`grill-with-docs`):** Audit 5 dimensions (`Scope`, `Edge/Failure Modes`, `Contracts/Data`, `Security/Permissions`, `Test Oracles`). For any ambiguous dimension, ask up to 3–5 targeted questions with proposed defaults before drafting; do not finalize until every dimension is Resolved or logged as an Assumption + Owner.
3. Record objective, scope/exclusions, dependencies, and governing requirements (or `NOT_APPLICABLE` + reason); link parent REQ IDs without duplicating SRS text.
4. For brownfield work, inspect current behavior via bounded reads (`context get --file PATH --outline --format slim`) and separate observed facts from proposed deltas.
5. Specify observable scenarios, interface/data contracts, edge/negative cases, security/compatibility constraints, and unique testable `AC-*` IDs.
6. If modifying a governing SRS, declare an inline delta (`workflow set-delta` + `workflow delta-preview`) without editing the canonical SRS directly.
7. For bounded work omitting design or task stages, record an explicit omission via `workflow set-omission`.
8. Verify AC testability, record risks/unknowns, leave approval `NOT_APPROVED`, and run `corebase-devflow check --work-id ID`.

## Decision rules and boundaries

- Sole owner of `artifacts/work/{work-id-and-name}/requirements.md`. Never prescribe internal implementation details, edit milestone plans, infer approval, or scaffold downstream placeholders.

Example:
- Good: `AC-001: POST /tokens with expired refresh token returns HTTP 401 and error code TOKEN_EXPIRED without minting a session.`
- Bad: `AC-001: Auth works properly and uses Redis helper function check_token().`

## Output and handoff

Populate `templates/requirements.md` at `artifacts/work/{work-id-and-name}/requirements.md`. Run `context handoff --create --validate --work-id ID --skill devflow-engineering-specify` and suggest `devflow-engineering-design` or `devflow-engineering-tests`.

## Acceptance checklist

- [ ] Unused or preserved work ID (`FEAT|BUG|EN-NNN`); no milestone prerequisite imposed.
- [ ] Required headings present (`Work identity and scope`, `Behavioral specification`, `Risks, assumptions and blockers`, `Review and evidence status`, `Portable handoff`).
- [ ] Observable scenarios, negative/edge cases, contracts, and unique measurable `AC-*` IDs defined.
- [ ] Parent requirement traceability explicit without duplicating SRS text; no downstream placeholders created.
- [ ] Approval/evidence state honest; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
