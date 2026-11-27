# devflow-engineering-specify — engineering procedure

## Required context and entry

Run `corebase-devflow workflow init-work --type FEAT|BUG|EN --slug NAME` for new work, or `corebase-devflow context assemble --work-id ID --skill devflow-engineering-specify --format slim` for existing work. No milestone or roadmap prerequisite applies.

## Work method

1. Inspect existing artifacts/IDs. Preserve existing work IDs and canonical paths; allocate an unused `FEAT-001`, `BUG-001`, or `EN-001` ID for new work.
2. **Socratic Interrogation (when ambiguous):** Before drafting, resolve hidden decision branches (edge cases, failure modes, invariants) with 3–5 targeted questions, each with a proposed default. Skip if the user gave a complete spec.
3. Record explicit objective, scope/exclusions, dependencies, and governing project requirements (or `NOT_APPLICABLE` + reason); link parent REQ IDs without duplicating SRS text.
3. For brownfield changes, inspect current behavior via bounded reads (`context get --file PATH --outline --format slim`) and keep observed facts separate from proposed deltas.
4. Specify observable scenarios, interface/data contracts, edge/negative cases, security/compatibility constraints, and unique testable `AC-*` IDs.
5. If modifying a governing SRS, declare an inline living requirement delta (`workflow set-delta` + `workflow delta-preview`) without editing the canonical SRS directly.
6. For quick/bounded work omitting design or task stages, record an explicit stage-omission block via `workflow set-omission`.
7. Verify AC uniqueness/testability, record risks/unknowns, leave approval `NOT_APPROVED`, and run `corebase-devflow check --work-id ID`.

## Decision rules and boundaries

- Sole owner of `artifacts/{work-id-and-name}/requirements.md`. Never prescribe internal implementation details, edit milestone plans, infer approval, or scaffold downstream placeholder files.

Example:
- Good: `AC-001: POST /tokens with expired refresh token returns HTTP 401 and error code TOKEN_EXPIRED without minting a session.`
- Bad: `AC-001: Auth works properly and uses Redis helper function check_token().`

## Output and handoff

Populate `templates/requirements.md` at `artifacts/{work-id-and-name}/requirements.md`. Run `context handoff --create --validate --work-id ID --skill devflow-engineering-specify` and suggest `devflow-engineering-design` or `devflow-engineering-tests` manually.

## Acceptance checklist

- [ ] Unused or preserved work ID (`FEAT|BUG|EN-NNN`); no milestone prerequisite imposed.
- [ ] All required headings present (`Work identity and scope`, `Behavioral specification`, `Risks, assumptions and blockers`, `Review and evidence status`, `Portable handoff`).
- [ ] Observable scenarios, negative/edge cases, contracts, and unique measurable `AC-*` IDs defined.
- [ ] Parent requirement traceability explicit without duplicating SRS text; no downstream placeholders created.
- [ ] Approval/evidence state honest; complete Shared completion checks in `.corebase-devflow/shared/engineering-integrity.md`.
