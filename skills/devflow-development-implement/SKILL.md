---
name: devflow-development-implement
description: Implement approved work and collect actual test evidence using the host tools available.
---

# devflow-development-implement

## When to use

User explicitly authorizes implementing a selected ready task or bounded software change.

**Do not use for:** Do not perform unrelated refactors, invent test results or auto-invoke verification.

## Responsibility and boundaries

This skill owns only `tasks[].execution` in `artifacts/{work-id-and-name}/implementation-tasks.yaml`. Planning fields belong to tasks; verification fields belong to verify. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/execution-check.json` for observed check receipts and the deterministic task runtime to update execution fields; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-quality-verify. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
