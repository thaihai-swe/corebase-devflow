---
name: devflow-product-discover
description: Research product problems or existing repository behavior and surface evidence, constraints, unknowns and risks.
---

# devflow-product-discover

## When to use

User asks for evidence-backed discovery of an existing product, problem, workflow or codebase.

**Do not use for:** Do not approve product strategy, change implementation, or manufacture stakeholder research.

## Responsibility and boundaries

This skill owns `docs/product/discovery.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/discovery-report.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-product-define, devflow-engineering-specify. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
