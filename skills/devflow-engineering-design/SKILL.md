---
name: devflow-engineering-design
description: Convert approved work requirements into detailed engineering design without altering requirements silently.
---

# devflow-engineering-design

## When to use

User requests implementation-level technical contracts for a selected approved work item.

**Do not use for:** Do not implement code, generate a replacement system architecture, or silently accept ambiguous behavior.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/technical-design.md` (or the adopter project's pre-existing reconciled equivalent). Do not edit other skills’ outputs. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/technical-design.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-engineering-tests. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
