---
name: devflow-quality-verify
description: Assess observed evidence for work-item acceptance; never manufacture test results.
---

# devflow-quality-verify

## When to use

User requests independent review of a selected implementation against acceptance criteria and engineering rules.

**Do not use for:** Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/verification-report.md` (or the adopter project's pre-existing reconciled equivalent). It also owns only `tasks[].verification` in the canonical `implementation-tasks.yaml`. Preserve task specifications and execution fields.

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/workflow-and-handoffs.md` (source kit: `shared/workflow-and-handoffs.md`). Resolve inputs using `.corebase-devflow/shared/context-selection.md`.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/verification-report.md` to structure the output; validate with `references/quality-checklist.md`.

## Manual handoff

Suggested next skill(s): devflow-quality-release, devflow-development-implement. Return the shared portable handoff.
