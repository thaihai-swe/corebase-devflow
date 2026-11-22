---
name: devflow-quality-release
description: Assess product release readiness from verified software, compatibility and operational evidence.
---

# devflow-quality-release

## When to use

User requests release-readiness analysis of a clearly identified scope based on verification evidence.

**Do not use for:** Do not deploy, publish, automatically run a release, or substitute for authorized sign-off.

## Responsibility and boundaries

This skill owns `artifacts/releases/{release-id-and-name}/release-readiness.md` and, only for an applicable named milestone closure assessment, separate `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` evidence (or the adopter project's pre-existing reconciled equivalent). Do not edit other skills’ outputs. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/release-readiness.md` and, only when applicable, `templates/milestone-verification.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): none by default. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
