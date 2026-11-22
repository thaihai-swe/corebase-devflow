---
name: devflow-quality-verify
description: Assess observed evidence for work-item acceptance; never manufacture test results.
---

# devflow-quality-verify

## When to use

User requests independent review of a selected implementation against acceptance criteria and engineering rules.

**Do not use for:** Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/verification-report.md` (or the adopter project's pre-existing reconciled equivalent). It also owns only `tasks[].verification` in the canonical `implementation-tasks.yaml`. Preserve task specifications and execution fields. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/verification-report.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-quality-release, devflow-development-implement. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
