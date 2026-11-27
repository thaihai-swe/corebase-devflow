---
name: devflow-quality-release
description: Assess product release readiness from verified software, compatibility and operational evidence.
---

# devflow-quality-release

## When to use

User requests release-readiness analysis of a clearly identified scope based on verification evidence.

**Do not use for:** Do not deploy, publish, automatically run a release, or substitute for authorized sign-off.

## Responsibility and boundaries

This skill owns `artifacts/releases/{release-id-and-name}/release-readiness.md` and, only for an applicable named milestone closure assessment, separate `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` evidence (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/release-readiness.md` and, only when applicable, `templates/milestone-verification.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): none by default. Return the shared portable handoff.
