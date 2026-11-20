---
name: devflow-product-define
description: Define product scope and normative product-level needs without designing component implementation.
---

# devflow-product-define

## When to use

User requests product-level purpose, scope, capabilities, or a requirements baseline.

**Do not use for:** Do not decompose a single feature into implementation tasks or approve product scope on behalf of the user.

## Responsibility and boundaries

This skill owns `docs/product/product-definition.md` and the explicitly requested, applicable project-wide `docs/requirements/software-requirements.md` baseline (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/product-requirements.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-architecture-design, devflow-planning-roadmap. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
