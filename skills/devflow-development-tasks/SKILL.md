---
name: devflow-development-tasks
description: Decompose an accepted technical design into dependency-ordered, verifiable engineering tasks.
---

# devflow-development-tasks

## When to use

User wants an executable implementation task plan from resolved scope, applicable design decisions and a test strategy. Existing authoritative scoped decisions can satisfy these inputs without extra files.

**Do not use for:** Do not create a second roadmap or implement changes while planning tasks.

## Responsibility and boundaries

This skill owns plan metadata and task specifications in `artifacts/{work-id-and-name}/implementation-tasks.json`. Preserve execution and verification fields. Approval decisions belong to the authorized reviewer.

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/implementation-tasks.json` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): devflow-development-implement. Return the shared portable handoff.
