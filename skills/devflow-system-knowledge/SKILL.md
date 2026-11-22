---
name: devflow-system-knowledge
description: Curate durable project knowledge with sources, scope, freshness and trust, without promoting notes into requirements.
---

# devflow-system-knowledge

## When to use

User requests to record, reconcile, or refresh source-backed project knowledge, standards or glossary terms.

**Do not use for:** Do not turn unverified notes into binding instructions or create a hidden memory database.

## Responsibility and boundaries

This skill owns `docs/project/memory/{work_id}.md` (or the adopter project's pre-existing reconciled equivalent). Do not edit other skills’ outputs. Explicit user invocation only; never chain skills or invent approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` and resolve required inputs and conditional applicability. Apply only relevant sections of `.corebase-devflow/shared/context-selection.md` and the per-skill operating contract in `.corebase-devflow/shared/workflow-and-handoffs.md`. Record source paths/revisions; missing, stale, partial or contradictory mandatory context is BLOCKED.

## Execution

Read `references/procedure.md` for the work method and boundaries; use only applicable details. Use bounded context tools when needed; retrieval grants no permission, and unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/knowledge-record.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): none by default. Return the minimum portable handoff defined in the shared workflow contract; suggestion is not authorization.
