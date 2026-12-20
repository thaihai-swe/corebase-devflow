# devflow-engineering-design — engineering procedure

## Required context and entry

Use entry inputs.

## Work method

1. Resolve accepted work requirements/ACs and governing architecture constraints with exact source revisions.
2. Inspect code, tests and installed APIs. Cite `OBSERVED | INFERRED | ASSUMED | UNKNOWN`. Compare reuse, no change and the smallest alternative against ACs, failure cost and reversibility. Name the deciding constraint.
3. Hide internals behind narrow interfaces. Specify signatures, types, schemas, transitions, invariants, errors and compatibility. Isolate I/O and clocks at test seams (`NOT_RUN`); avoid abstractions before three concrete uses.
4. Review boundaries and invariants, consumer dependencies and side effects before simplification, and abuse, failure and recovery paths.
5. Set `promote_to_adr: true` for system architecture changes, new external dependencies, public contract breaks or trust/security boundary changes. State the ADR question; otherwise set `promote_to_adr: false`.
6. Link decisions to AC IDs and code locations without restating requirements. Record migration/rollback effects and unresolved blockers.

For interface changes trace producer and consumers; plan compatibility checks and rollback. For larger changes group by independently verifiable delivery units and name integration seams. Review `check --work-id ID --spec` on current layouts.

## Decision rules and boundaries

- Reference canonical shared designs and ADRs by path/ID; do not replace system architecture, edit code, or silently resolve requirement ambiguity.

## Output and handoff

Populate `templates/technical-design.md` at `artifacts/work/{work-id-and-name}/technical-design.md`. Handoff: interfaces, ADRs. `context handoff --create --validate --work-id ID --skill devflow-engineering-design`.

## Acceptance checklist

- [ ] Interfaces state concrete inputs, outputs, errors, and compatibility constraints.
- [ ] Design-to-AC mapping covers all in-scope behavior or records blockers.
- [ ] Existing source signatures are verified (`OBSERVED`) rather than assumed.
- [ ] `promote_to_adr` is explicitly evaluated (`true` or `false`); negative/security/recovery seams are defined.
- [ ] Apply shared completion checks.
