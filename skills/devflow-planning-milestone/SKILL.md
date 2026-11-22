---
name: devflow-planning-milestone
description: Plan optional milestone grouping and integration gates by reference to independent work IDs and paths.
---

# devflow-planning-milestone

## When to use

User selects an optional milestone to plan integrated outcomes and allocate existing or proposed independent work.

**Do not use for:** Do not create or own work requirements, write implementation tasks or certify milestone completion.

## Responsibility and boundaries

This skill owns `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` and optional local `milestone-requirements.md` allocations only (or the adopter project's pre-existing reconciled equivalent). Do not edit other skills’ outputs. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/milestone-plan.md` and, when applicable, `templates/milestone-requirements.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-engineering-specify. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
