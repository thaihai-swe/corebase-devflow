---
name: devflow-engineering-tests
description: Specify repeatable tests and test data for requirements before or during coding.
---

# devflow-engineering-tests

## When to use

User requests test scenario and oracle design for specific acceptance criteria.

**Do not use for:** Do not claim tests executed or mark a planned scenario as passing.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/test-specification.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/test-specification.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-development-tasks. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
