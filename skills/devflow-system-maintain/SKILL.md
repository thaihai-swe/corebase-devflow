---
name: devflow-system-maintain
description: "Maintain the skills package itself: naming, triggers, ownership, consistency and portability."


---

# devflow-system-maintain

## When to use

User explicitly requests diagnosis or maintenance of DevFlow-installed skills, runtime, contracts or source-kit tooling.

**Do not use for:** Do not modify the adopter application or treat installed runtime files as editable source-kit authority.

## Responsibility and boundaries

This skill owns `docs/00-project/maintenance/{work_id}/skill-diagnostics.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Classify scope as installed-project diagnostics or source-kit maintenance; identify which files are installer-managed and which are project-owned.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/skill-diagnostics.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): none by default. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
