---
name: devflow-engineering-design
description: Convert approved work requirements into detailed engineering design without altering requirements silently.
---

# devflow-engineering-design

## When to use

User requests implementation-level technical contracts for a selected approved work item.

**Do not use for:** Do not implement code, generate a replacement system architecture, or silently accept ambiguous behavior.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/technical-design.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/workflow-and-handoffs.md` (source kit: `shared/workflow-and-handoffs.md`). Resolve inputs using `.corebase-devflow/shared/context-selection.md`.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/technical-design.md` to structure the output; validate with `references/quality-checklist.md`.

## Manual handoff

Suggested next skill(s): devflow-engineering-tests. Return the shared portable handoff.
