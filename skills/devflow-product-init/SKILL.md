---
name: devflow-product-init
description: Inspect, validate, and reconcile a DevFlow workspace already scaffolded by install.sh, or advise on adoption of an existing project without overwriting its content.
---

# devflow-product-init

## When to use

User requests a project inventory, DevFlow adoption check, workspace orientation or non-destructive initialization review.

**Do not use for:** Do not replace install.sh, overwrite starter files, invent a technology stack or write the PRD.

## Responsibility and boundaries

This skill owns `docs/project/project-profile.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/workflow-and-handoffs.md` (source kit: `shared/workflow-and-handoffs.md`). Resolve inputs using `.corebase-devflow/shared/context-selection.md`.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/project-profile.md` to structure the output; validate with `references/quality-checklist.md`.

## Manual handoff

Suggested next skill(s): devflow-product-discover, devflow-product-define. Return the shared portable handoff.
