---
name: devflow-engineering-specify
description: Write implementation-ready feature behavior for a standalone feature or selected milestone feature; single owner of feature FR/NFR and acceptance criteria.


---

# devflow-engineering-specify

## When to use

User selects an existing milestone feature to complete its behavioral requirements and acceptance criteria.

**Do not use for:** Do not prescribe implementation details or invent a missing product approval.

## Responsibility and boundaries

This skill owns **only the behavioral sections** of `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Identify selected feature, authorized requested behavior, governing scope and existing requirement IDs; distinguish new feature from change delta.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/feature-behavior-sections.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-engineering-design, devflow-engineering-tests. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
