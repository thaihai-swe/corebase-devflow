# devflow-engineering-specify — engineering procedure

## Required context and entry

New: `workflow init-work --type FEAT|BUG|EN --slug NAME` (incident: `--from-incident PATH`). Existing: use entry once. Size by impact: `workflow route --signal NAME --risk FLAG` as applicable.

## Work method

1. Inspect artifacts including `investigation.md`. Preserve IDs/paths; allocate unused IDs.
2. **Socratic Gate (`grill-with-docs`):** Audit `Scope`, `Edge/Failure`, `Contracts`, `Security`, `Oracles`, and `docs/project/conventions.md` (Constitution). Ask 1 question at a time (up to 3–5) with defaults, then give 2–3 options with trade-offs; finalize when Resolved or Assumption + Owner.
3. Record objective, V1 scope vs. exclusions, dependencies, and governing requirements (`NOT_APPLICABLE` + reason if none); link parent REQ IDs without copying SRS text.
4. Brownfield: inspect behavior (`context get --file PATH --outline --format slim`) and record `ADDED/MODIFIED/REMOVED` deltas separately from observed facts.
5. Specify observable scenarios, interface/data contracts, edge/negative cases, security/compatibility constraints, and unique testable `AC-*` IDs.
6. For SRS changes declare a delta (`workflow set-delta` + `workflow delta-preview`) without editing the canonical SRS directly.
7. Record bounded design/task omissions with `workflow set-omission`.
8. Verify AC testability, record risks/unknowns, leave approval `NOT_APPROVED`, and run `check --work-id ID --spec` (legacy: check and review manually).
   Show REQ → AC → tests and gaps. Ask the highest-impact question first. Compare ACs to independently predicted failures; flag contradictions.

## Decision rules and boundaries

- Own requirements only. No implementation prescriptions, milestone edits, inferred approval, downstream placeholders or vague ACs. Clarify or mark `BLOCKED`.

Example:
- Good: `AC-001: POST /tokens with expired refresh token returns HTTP 401 and error code TOKEN_EXPIRED without minting a session.`
- Bad: `AC-001: Auth works properly and uses Redis helper function check_token().`

## Output and handoff

Populate `templates/requirements.md` at `artifacts/work/{work-id-and-name}/requirements.md`. Handoff: REQ/AC changes. `context handoff --create --validate --format slim --work-id ID --skill devflow-engineering-specify`; suggest `devflow-engineering-design` or `devflow-engineering-tests`.

## Acceptance checklist

- [ ] Unused or preserved work ID (`FEAT|BUG|EN-NNN`); no milestone prerequisite imposed.
- [ ] Required headings present (`Work identity and scope`, `Behavioral specification`, `Risks, assumptions and blockers`, `Review and evidence status`, `Portable handoff`).
- [ ] Observable scenarios, negative/edge cases, contracts, and unique `AC-*` IDs defined.
- [ ] Parent REQ links explicit without copying SRS text; no downstream placeholders created.
- [ ] Approval/evidence state honest; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
