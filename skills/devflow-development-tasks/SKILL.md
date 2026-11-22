---
name: devflow-development-tasks
description: Decompose an accepted technical design into dependency-ordered, verifiable engineering tasks.
---

# devflow-development-tasks

## When to use

User wants an executable implementation task plan from resolved scope, applicable design decisions and a test strategy. Existing authoritative scoped decisions can satisfy these inputs without extra files.

**Do not use for:** Do not create a second roadmap or implement changes while planning tasks.

## Responsibility and boundaries

This skill owns plan metadata and task specifications in `artifacts/{work-id-and-name}/implementation-tasks.yaml`. Preserve execution and verification fields. Approval decisions belong to the authorized reviewer. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/implementation-tasks.yaml` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-development-implement. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
