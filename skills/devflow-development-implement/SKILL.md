---
name: devflow-development-implement
description: Implement approved work and collect actual test evidence using the host tools available.
---

# devflow-development-implement

## When to use

User explicitly authorizes implementing a selected ready task or bounded software change.

**Do not use for:** Do not perform unrelated refactors, invent test results or auto-invoke verification.

## Responsibility and boundaries

This skill owns only `tasks[].execution` in `artifacts/{work-id-and-name}/implementation-tasks.yaml`. Planning fields belong to tasks; verification fields belong to verify.

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/workflow-and-handoffs.md` (source kit: `shared/workflow-and-handoffs.md`). Resolve inputs using `.corebase-devflow/shared/context-selection.md`.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/execution-check.json` for observed check receipts and the deterministic task runtime to update execution fields; validate with `references/quality-checklist.md`.

## Manual handoff

Suggested next skill(s): devflow-quality-verify. Return the shared portable handoff.
