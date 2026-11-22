---
name: devflow-product-define
description: Define product scope and normative product-level needs without designing component implementation.
---

# devflow-product-define

## When to use

User requests product-level purpose, scope, capabilities, or a requirements baseline.

**Do not use for:** Do not decompose a single feature into implementation tasks or approve product scope on behalf of the user.

## Responsibility and boundaries

This skill owns `docs/product/product-definition.md` and the explicitly requested, applicable project-wide `docs/requirements/software-requirements.md` baseline (or the adopter project's pre-existing reconciled equivalent). Do not edit other skills’ outputs. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/product-requirements.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-architecture-design, devflow-planning-roadmap. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
