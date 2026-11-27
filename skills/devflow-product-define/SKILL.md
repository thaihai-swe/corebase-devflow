---
name: devflow-product-define
description: Define product scope and normative product-level needs without designing component implementation.
---

# devflow-product-define

## When to use

User requests product-level purpose, scope, capabilities, or a requirements baseline.

**Do not use for:** Do not decompose a single feature into implementation tasks or approve product scope on behalf of the user.

## Responsibility and boundaries

This skill owns `docs/product/product-definition.md` and the explicitly requested, applicable project-wide `docs/requirements/software-requirements.md` baseline (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/product-requirements.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): devflow-architecture-design, devflow-planning-roadmap. Return the shared portable handoff.
