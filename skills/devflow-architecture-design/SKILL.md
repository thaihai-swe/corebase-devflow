---
name: devflow-architecture-design
description: Define system-level component boundaries, interfaces, nonfunctional drivers and structural tradeoffs.
---

# devflow-architecture-design

## When to use

User requests system-level structure, components, deployment boundaries or significant cross-component design.

**Do not use for:** Do not generate a feature implementation plan or record an unapproved ADR as binding.

## Responsibility and boundaries

This skill owns `docs/architecture/architecture-overview.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/workflow-and-handoffs.md` (source kit: `shared/workflow-and-handoffs.md`). Resolve inputs using `.corebase-devflow/shared/context-selection.md`.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/system-architecture.md` to structure the output; validate with `references/quality-checklist.md`.

## Manual handoff

Suggested next skill(s): devflow-architecture-decision, devflow-planning-roadmap, devflow-engineering-design. Return the shared portable handoff.
