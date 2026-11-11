---
name: devflow-system-knowledge
description: Curate durable project knowledge with sources, scope, freshness and trust, without promoting notes into requirements.


---

# devflow-system-knowledge

## When to use

User requests to record, reconcile, or refresh source-backed project knowledge, standards or glossary terms.

**Do not use for:** Do not turn unverified notes into binding instructions or create a hidden memory database.

## Responsibility and boundaries

This skill owns `docs/00-project/memory/{work_id}.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Select one scoped knowledge question, convention or terminology change and identify its bounded domain and intended consumers.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/knowledge-record.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): none by default. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
