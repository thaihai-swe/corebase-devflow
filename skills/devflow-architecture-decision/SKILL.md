---
name: devflow-architecture-decision
description: Record and revisit important architecture/design decisions with alternatives and consequences.
---

# devflow-architecture-decision

## When to use

User requests an explicit technical tradeoff decision or revision to a documented architectural choice.

**Do not use for:** Do not silently rewrite accepted ADR history or treat a recommendation as authorized approval.

## Responsibility and boundaries

This skill owns `docs/architecture/decisions/{work_id}.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/architecture-decision.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): devflow-architecture-design, devflow-engineering-design. Return the shared portable handoff.
