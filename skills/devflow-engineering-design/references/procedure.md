# devflow-engineering-design — engineering procedure

## Required context and entry

Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-design --format slim` and read `references/contract.json`.

## Work method

1. Resolve accepted work requirements/ACs and governing architecture constraints with exact source revisions.
2. Inspect existing code and test signatures with bounded symbol reads (`context get --file PATH --symbol NAME --with-imports --format slim`); verify signatures rather than assuming them and tag evidence (`OBSERVED | INFERRED | ASSUMED | UNKNOWN`).
3. Define **deep modules** (simple interfaces hiding rich internals; avoid shallow pass-through wrappers) with concrete signatures, types, schemas, state transitions, invariants, errors, compatibility constraints, and explicit **Testable Seams** (boundaries isolating I/O, network, DB, or clock behind narrow adapters so tests run deterministically without brittle mocks).
4. Run a brief **3-lens critique** (Architect: boundaries/invariants; Simplifier: remove unnecessary abstractions; Adversary: abuse/failure/recovery paths) and define concrete test seams (`NOT_RUN`).
5. **ADR Promotion Trigger:** Evaluate whether any decision changes system-wide architecture, introduces a new external dependency, breaks a public contract, or alters a security/trust boundary. If yes, set frontmatter `promote_to_adr: true`, name the proposed ADR question, and recommend `devflow-architecture-decision` in handoff; otherwise set `promote_to_adr: false`.
6. Map every design decision to AC IDs, affected code locations, and migration/rollback effects; record unresolved decisions as blockers.

## Decision rules and boundaries

- Reference canonical shared designs and ADRs by path/ID; do not replace system architecture, edit code, or silently resolve requirement ambiguity.

## Output and handoff

Populate `templates/technical-design.md` at `artifacts/work/{work-id-and-name}/technical-design.md`. Run `context handoff --create --validate --work-id ID --skill devflow-engineering-design` and suggest `devflow-engineering-tests` (or `devflow-architecture-decision` when `promote_to_adr: true`).

## Acceptance checklist

- [ ] Interfaces state concrete inputs, outputs, errors, and compatibility constraints.
- [ ] Design-to-AC mapping covers all in-scope behavior or records blockers.
- [ ] Existing source signatures are verified (`OBSERVED`) rather than assumed.
- [ ] `promote_to_adr` is explicitly evaluated (`true` or `false`); negative/security/recovery seams are defined.
- [ ] Complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
