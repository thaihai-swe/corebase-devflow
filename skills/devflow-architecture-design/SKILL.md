---
name: devflow-architecture-design
description: Define system-level component boundaries, interfaces, nonfunctional drivers and structural tradeoffs.


---

# devflow-architecture-design

## When to use

User requests system-level structure, components, deployment boundaries or significant cross-component design.

**Do not use for:** Do not generate a feature implementation plan or record an unapproved ADR as binding.

## Responsibility and boundaries

This skill owns `docs/03-architecture/architecture-overview.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Extract architectural drivers, critical scenarios and NFRs from canonical requirements; rank tradeoffs rather than treating all constraints as equal.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/system-architecture.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-architecture-decision, devflow-planning-roadmap, devflow-engineering-design. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
