# devflow-architecture-design — engineering procedure

## Required context and entry

Run `corebase-devflow context get --file docs/product/requirements.md --outline --format slim`.

## Work method

1. Extract architectural drivers, critical scenarios, and measurable NFRs from canonical requirements; rank tradeoffs explicitly.
2. For brownfield systems, map observed components, interfaces, dependencies (checking manifests/installed versions rather than assuming APIs), data owners, and deployment boundaries; mark assumptions explicitly.
3. Define **deep-module** target components (one owner per responsibility, narrow interfaces hiding complexity, no shallow pass-through layers), interaction contracts, state/data flows, trust zones, and explicit **Testable Seams** (ports/adapters isolating external I/O, storage, and time).
4. Critique the design against requirements/constraints through **3 lenses** (Architect / Simplifier / Adversary) covering startup, normal, failure, degradation, recovery, security, and compatibility without biasing toward a preferred option; recommend human-authorized fresh-session review for high-risk boundaries.
5. Evaluate at least two options for consequential tradeoffs (or document one-option constraints); link existing ADRs or flag needed ADRs.
6. Specify migration/rollout considerations and conformance checks; place detailed threat models, persistent schemas, or public API contracts in on-demand `docs/architecture/{security,data-model,api}.md` when needed, and link any diagrams cleanly by path.

## Decision rules and boundaries

- Respect existing `docs/architecture/overview.md` status (`corebase-devflow lifecycle --file docs/architecture/overview.md`); a `NOT_STARTED` starter supplies structure, not approved constraints.
- Separate observed from proposed architecture. Do not generate a feature implementation plan, record unapproved ADRs as binding, or introduce speculative abstractions/distributed layers when simpler existing boundaries suffice.

## Output and handoff

Populate `templates/system-architecture.md` at `docs/architecture/overview.md` (or reconciled equivalent). Return the minimum portable handoff; suggest `devflow-architecture-decision`, `devflow-planning-roadmap`, or `devflow-engineering-design` manually.

## Acceptance checklist

- [ ] NFRs and major components map to explicit evidence or decisions.
- [ ] Trust zones, interfaces, state/data owners, and failure paths are specified.
- [ ] Consequential tradeoffs identify alternatives and unresolved decisions.
- [ ] Proposed architecture is never described as approved or already implemented; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
