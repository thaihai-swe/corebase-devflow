---
name: devflow-engineering-specify
description: Create or update implementation-ready work requirements from an explicit objective; sole owner of work scope, FR/NFR and acceptance criteria.
---

# devflow-engineering-specify

## When to use

User provides an explicit standalone work objective or selects existing work to define its requirements and acceptance criteria. No milestone prerequisite applies.

**Do not use for:** Do not prescribe implementation details or invent a missing product approval.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/requirements.md` (or the adopter project's pre-existing reconciled equivalent). Do not edit other skills’ outputs. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/requirements.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-engineering-design, devflow-engineering-tests. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
