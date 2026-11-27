---
name: devflow-system-maintain
description: "Maintain the skills package itself: naming, triggers, ownership, consistency and portability."
---

# devflow-system-maintain

## When to use

User explicitly requests diagnosis or maintenance of DevFlow-installed skills, runtime, contracts or source-kit tooling.

**Do not use for:** Do not modify the adopter application or treat installed runtime files as editable source-kit authority.

## Responsibility and boundaries

This skill owns `docs/project/maintenance/{work_id}/skill-diagnostics.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/skill-diagnostics.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): none by default. Return the shared portable handoff.
