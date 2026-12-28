# devflow-engineering-specify — engineering procedure

## Required context and entry

New: `workflow init-work --type FEAT|BUG|EN --slug NAME` (incident: `--from-incident PATH`). Trace callers, consumers and tests. Assess impact from evidence.

## Work method

1. Inspect artifacts including `investigation.md`. Preserve IDs/paths; allocate unused IDs.
2. Check scope, failures, contracts, security and `docs/engineering/conventions.md`. Trace actor → permission → state change → retry/rollback. Consult authority first. For material ambiguity, show where alternatives differ in one concrete case. Ask the highest-impact prerequisite question first with trade-offs. Name the owner; block unsafe assumptions.
3. Record objective, scope, exclusions, dependencies and governing requirements (`NOT_APPLICABLE` + reason if none). Link parent REQ IDs; never copy SRS text.
4. Brownfield: inspect behavior (`context get --file PATH --outline`) and record `ADDED/MODIFIED/REMOVED` deltas separately from observed facts.
5. Specify observable scenarios, interface/data contracts, edge/negative cases, security/compatibility constraints, and unique testable `AC-*` IDs.
6. Declare SRS changes (`workflow set-delta` + `workflow delta-preview`); never edit the SRS.
7. Record bounded design/task omissions with `workflow set-omission`.
8. Verify AC testability, record risks/unknowns, leave approval `NOT_APPROVED`, and run `check --work-id ID --spec` (legacy: check and review manually).
   Show REQ → AC → tests and gaps. Compare ACs to independently predicted failures; flag contradictions.

## Decision rules and boundaries

- Requirements only. No milestone edits, downstream placeholders or vague ACs. Clarify or mark `BLOCKED`.

## Output and handoff

Handoff: REQ/AC changes. `context handoff --create --validate --work-id ID --skill devflow-engineering-specify`.

## Acceptance checklist

- [ ] Unused or preserved work ID (`FEAT|BUG|EN-NNN`); no milestone prerequisite imposed.
- [ ] All required template headings present.
- [ ] Scenarios, negative/edge cases, contracts and unique `AC-*` IDs covered.
- [ ] Parent REQ links, no copied SRS or downstream placeholders.
- [ ] Approval/evidence state honest.
