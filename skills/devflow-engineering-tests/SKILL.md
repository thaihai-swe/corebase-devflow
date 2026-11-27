---
name: devflow-engineering-tests
description: Specify repeatable tests and test data for requirements before or during coding.
---

# devflow-engineering-tests

## When to use

User requests test scenario and oracle design for specific acceptance criteria.

**Do not use for:** Do not claim tests executed or mark a planned scenario as passing.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/test-specification.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/test-specification.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): devflow-development-tasks. Return the shared portable handoff.
