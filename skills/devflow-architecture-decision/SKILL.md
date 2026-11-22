---
name: devflow-architecture-decision
description: Record and revisit important architecture/design decisions with alternatives and consequences.
---

# devflow-architecture-decision

## When to use

User requests an explicit technical tradeoff decision or revision to a documented architectural choice.

**Do not use for:** Do not silently rewrite accepted ADR history or treat a recommendation as authorized approval.

## Responsibility and boundaries

This skill owns `docs/architecture/decisions/{work_id}.md` (or the adopter project's pre-existing reconciled equivalent). Do not edit other skills’ outputs. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/architecture-decision.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-architecture-design, devflow-engineering-design. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
