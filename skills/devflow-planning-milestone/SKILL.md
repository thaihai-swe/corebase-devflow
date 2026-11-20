---
name: devflow-planning-milestone
description: Plan optional milestone grouping and integration gates by reference to independent work IDs and paths.
---

# devflow-planning-milestone

## When to use

User selects an optional milestone to plan integrated outcomes and allocate existing or proposed independent work.

**Do not use for:** Do not create or own work requirements, write implementation tasks or certify milestone completion.

## Responsibility and boundaries

This skill owns `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` and optional local `milestone-requirements.md` allocations only (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/milestone-plan.md` and, when applicable, `templates/milestone-requirements.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-engineering-specify. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
