---
name: devflow-system-knowledge
description: Curate durable project knowledge with sources, scope, freshness and trust, without promoting notes into requirements.
---

# devflow-system-knowledge

## When to use

User requests to record, reconcile, or refresh source-backed project knowledge, standards or glossary terms.

**Do not use for:** Do not turn unverified notes into binding instructions or create a hidden memory database.

## Responsibility and boundaries

This skill owns `docs/project/memory/{work_id}.md` (or the adopter project's pre-existing reconciled equivalent).

## Entry and context

Read `references/contract.json` and `.corebase-devflow/shared/core-protocol.md` (source kit: `shared/core-protocol.md`). Fetch specific sections of `workflow-and-handoffs.md`, `context-selection.md`, or `task-workflow.md` on demand.

## Execution

Apply relevant steps in `references/procedure.md`.

## Deliverable and review

Use `templates/knowledge-record.md` to structure the output; validate against `## Acceptance checklist` in `references/procedure.md`.

## Manual handoff

Suggested next skill(s): none by default. Return the shared portable handoff.
