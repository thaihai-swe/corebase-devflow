---
name: devflow-product-init
description: Inspect, validate, and reconcile a DevFlow workspace already scaffolded by install.sh, or advise on adoption of an existing project without overwriting its content.
---

# devflow-product-init

## When to use

User requests a project inventory, DevFlow adoption check, workspace orientation or non-destructive initialization review.

**Do not use for:** Do not replace install.sh, overwrite starter files, invent a technology stack or write the PRD.

## Responsibility and boundaries

This skill owns `docs/project/project-profile.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/project-profile.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-product-discover, devflow-product-define. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
