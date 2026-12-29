# devflow-engineering-specify

## Required context and entry

New: `workflow init-work --type FEAT|BUG|EN --slug NAME` (incident: `--from-incident PATH`). Trace impact through callers, consumers and tests.

## Work method

1. Inspect artifacts including `investigation.md`. Preserve paths/IDs; allocate only unused IDs.
2. Check scope, failures, contracts, security and `docs/engineering/conventions.md`. Trace actor → permission → state change → retry/rollback. Check authority first. For material ambiguity, show one differing outcome and trade-offs. Ask the owner the highest-impact prerequisite first. Block unsafe assumptions.
3. Record objective, scope, exclusions, dependencies and governing REQ links (`NOT_APPLICABLE` + reason if none). Never copy SRS text.
4. Brownfield: inspect behavior (`context get --file PATH --outline`) and record `ADDED/MODIFIED/REMOVED` deltas separately from observed facts.
5. Specify observable scenarios, interface/data contracts, edge/negative cases, security/compatibility constraints, and unique testable `AC-*` IDs.
6. Declare SRS changes (`workflow set-delta` + `workflow delta-preview`); never edit the SRS.
7. Record bounded design/task omissions with `workflow set-omission`.
8. Record risks/unknowns. Leave `NOT_APPROVED`. Run `check --work-id ID --spec` (legacy: check and review manually).
   Show REQ → AC → tests and gaps. Compare ACs to independently predicted failures; flag contradictions.

## Decision rules and boundaries

- Requirements only. No milestone edits, downstream placeholders or vague ACs. Clarify or mark `BLOCKED`.

## Output and handoff

Handoff: REQ/AC changes. `context handoff --create --validate --work-id ID --skill devflow-engineering-specify`.

## Acceptance checklist

- [ ] Valid `FEAT|BUG|EN-NNN` ID; milestone optional.
- [ ] Required headings present.
- [ ] Testable ACs cover scenarios, boundaries, failures and contracts.
- [ ] Parent REQ links, no copied SRS.
- [ ] Approval/evidence state honest.
