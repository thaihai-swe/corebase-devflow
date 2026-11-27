---
name: devflow-planning-milestone
description: Plan optional milestone grouping and integration gates by reference to independent work IDs and paths.
---

# devflow-planning-milestone

## When to use

User selects an optional milestone to plan integrated outcomes and allocate existing or proposed independent work.

**Do not use for:** Do not create or own work requirements, write implementation tasks or certify milestone completion.

## Responsibility and boundaries

This skill owns `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` and optional local `milestone-requirements.md` allocations only (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/milestone-plan.md` and, when applicable, `templates/milestone-requirements.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): devflow-engineering-specify. Return the shared portable handoff.
