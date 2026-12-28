# devflow-engineering-design — engineering procedure

## Required context and entry

Pin exact revisions of requirements, ACs and governing architecture.

## Work method

1. Inspect code, tests and installed APIs. Cite `OBSERVED | INFERRED | ASSUMED | UNKNOWN`.
2. Compare reuse, no change and the smallest alternative by AC fit, failure cost and reversibility. Name the deciding constraint.
3. Hide internals. Specify narrow signatures, types, schemas, transitions, invariants, errors and compatibility. Isolate I/O and clocks for tests (`NOT_RUN`). Require three concrete uses before abstracting.
4. Before simplifying, review boundaries, invariants, consumers, side effects, abuse, failure and recovery.
5. Set `promote_to_adr: true` and state the question for system architecture changes, new external dependencies, public contract breaks or trust/security boundary changes; otherwise `promote_to_adr: false`.
6. Link decisions to AC IDs and code, not copied requirements. Record migration, rollback and blockers.

Trace changed interfaces from producer to consumers; plan compatibility checks and rollback. Split larger changes into independently verifiable units with integration seams. Review `check --work-id ID --spec` on current layouts.

## Decision rules and boundaries

- Cite canonical shared designs and ADRs by path/ID. Escalate ambiguous requirements.

## Output and handoff

Handoff: interfaces, ADRs. `context handoff --create --validate --work-id ID --skill devflow-engineering-design`.

## Acceptance checklist

- [ ] Concrete inputs, outputs, errors and compatibility.
- [ ] Every behavior mapped to ACs or blocked.
- [ ] Source signatures verified (`OBSERVED`).
- [ ] Explicit ADR flag and negative/security/recovery seams.
