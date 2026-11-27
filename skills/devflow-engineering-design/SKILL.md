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

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/technical-design.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): devflow-engineering-tests. Return the shared portable handoff.
