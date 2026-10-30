# devflow-architecture-design — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-architecture-design`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Extract architectural drivers, critical scenarios and NFRs from canonical requirements; rank tradeoffs rather than treating all constraints as equal.
2. Map current state when brownfield: components, interfaces, dependencies, data owners and deployment context; mark assumed boundaries explicitly.
3. Propose target components with one owner per responsibility, interaction contracts, state/data flows and trust zones.
4. Describe startup, normal and failure paths, external integration and degradation/recovery behavior; identify security and compatibility constraints.
5. Evaluate at least two plausible options for consequential tradeoffs or document why only one is feasible; link decisions to existing ADRs or propose a separate ADR.
6. Specify migration/rollout considerations and how each architectural driver will be assessed through tests or design review.
7. Keep diagrams as self-contained Mermaid `*.source.md` sources if needed; report unresolved decisions and affected downstream designs.

- Respect existing architecture-overview starter and its document status. Use the read-only assurance lifecycle check before declaring completion; do not treat the presence of a starter as approved architecture.

## Decision rules and boundaries

- Do not generate a feature implementation plan or record an unapproved ADR as binding.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/system-architecture.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
