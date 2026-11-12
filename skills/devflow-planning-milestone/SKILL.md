---
name: devflow-planning-milestone
description: Plan optional milestone grouping and integration gates by reference to independent work IDs and paths.


---

# devflow-planning-milestone

## When to use

User selects an optional milestone to plan integrated outcomes and allocate existing or proposed independent work.

**Do not use for:** Do not create or own work requirements, write implementation tasks or certify milestone completion.

## Responsibility and boundaries

This skill owns `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` and optional local `milestone-requirements.md` allocations only (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Resolve selected milestone ID, intended outcome, parent requirement references and recorded prerequisites; assess roadmap dependency readiness.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/milestone-plan.md` and, when applicable, `templates/milestone-requirements.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-engineering-specify. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
