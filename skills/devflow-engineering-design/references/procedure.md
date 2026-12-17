# devflow-engineering-design — engineering procedure

## Required context and entry

Use the skill entry once.

## Work method

1. Resolve accepted work requirements/ACs and governing architecture constraints with exact source revisions.
2. Inspect existing code, tests, and installed dependency manifests/sources (`context get --file PATH --symbol NAME --with-imports --format slim`); verify signatures and APIs (`OBSERVED`) rather than assuming them, tag evidence (`OBSERVED | INFERRED | ASSUMED | UNKNOWN`), and reuse existing repo solutions before designing new ones.
3. Define **deep modules** (narrow interfaces hiding internals; no premature abstractions before 3 concrete uses) with concrete signatures, types, schemas, state transitions, invariants, errors, compatibility constraints, and explicit **Testable Seams** (narrow adapters isolating I/O, network, DB, or clock).
4. Run a **3-lens critique** (Architect: boundaries/invariants; Simplifier: Chesterton's Fence—verify consumers, error behavior, and side effects before removing/simplifying; Adversary: abuse/failure/recovery paths) and define concrete test seams (`NOT_RUN`).
5. **ADR Promotion Trigger:** Evaluate whether any decision changes system-wide architecture, introduces a new external dependency, breaks a public contract, or alters a security/trust boundary. If yes, set frontmatter `promote_to_adr: true`, name the proposed ADR question, and recommend `devflow-architecture-decision` in handoff; otherwise set `promote_to_adr: false`.
6. Map every design decision to AC IDs, affected code locations, and migration/rollback effects; record unresolved decisions as blockers.

For interface changes trace producer and consumers; plan compatibility checks and rollback. For larger changes group by independently verifiable delivery units and name integration seams. Review `check --work-id ID --spec` on current layouts.

## Decision rules and boundaries

- Reference canonical shared designs and ADRs by path/ID; do not replace system architecture, edit code, or silently resolve requirement ambiguity.

## Output and handoff

Populate `templates/technical-design.md` at `artifacts/work/{work-id-and-name}/technical-design.md`. Handoff: interfaces, ADRs. `context handoff --create --validate --format slim --work-id ID --skill devflow-engineering-design`; suggest `devflow-engineering-tests` (or `devflow-architecture-decision` when `promote_to_adr: true`).

## Acceptance checklist

- [ ] Interfaces state concrete inputs, outputs, errors, and compatibility constraints.
- [ ] Design-to-AC mapping covers all in-scope behavior or records blockers.
- [ ] Existing source signatures are verified (`OBSERVED`) rather than assumed.
- [ ] `promote_to_adr` is explicitly evaluated (`true` or `false`); negative/security/recovery seams are defined.
- [ ] Complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
