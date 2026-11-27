---
name: devflow-engineering-specify
description: Create or update implementation-ready work requirements from an explicit objective; sole owner of work scope, FR/NFR and acceptance criteria.
---

# devflow-engineering-specify

## When to use

User provides an explicit standalone work objective or selects existing work to define its requirements and acceptance criteria. No milestone prerequisite applies.

**Do not use for:** Do not prescribe implementation details or invent a missing product approval.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/requirements.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/requirements.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): devflow-engineering-design, devflow-engineering-tests. Return the shared portable handoff.
