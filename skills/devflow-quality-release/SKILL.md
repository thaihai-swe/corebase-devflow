---
name: devflow-quality-release
description: Assess product release readiness from verified software, compatibility and operational evidence.


---

# devflow-quality-release

## When to use

User requests release-readiness analysis of a clearly identified scope based on verification evidence.

**Do not use for:** Do not deploy, publish, automatically run a release, or substitute for authorized sign-off.

## Responsibility and boundaries

This skill owns `artifacts/releases/{release-id-and-name}/release-readiness.md` and, only for an applicable named milestone closure assessment, separate `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` evidence (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Identify release candidate, included work IDs, evaluated revision, target environment and intended delivery mode.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/release-readiness.md` and, only when applicable, `templates/milestone-verification.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): none by default. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
