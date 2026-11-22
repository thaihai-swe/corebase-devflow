---
name: devflow-development-tasks
description: Decompose an accepted technical design into dependency-ordered, verifiable engineering tasks.
---

# devflow-development-tasks

## When to use

User wants an executable implementation task plan from resolved scope, applicable design decisions and a test strategy. Existing authoritative scoped decisions can satisfy these inputs without extra files.

**Do not use for:** Do not create a second roadmap or implement changes while planning tasks.

## Responsibility and boundaries

This skill owns plan metadata and task specifications in `artifacts/{work-id-and-name}/implementation-tasks.yaml`. Preserve execution and verification fields. Approval decisions belong to the authorized reviewer.

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/workflow-and-handoffs.md` (source kit: `shared/workflow-and-handoffs.md`). Resolve inputs using `.corebase-devflow/shared/context-selection.md`.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/implementation-tasks.yaml` to structure the output; validate with `references/quality-checklist.md`.

## Manual handoff

Suggested next skill(s): devflow-development-implement. Return the shared portable handoff.
