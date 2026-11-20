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

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/release-readiness.md` and, only when applicable, `templates/milestone-verification.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): none by default. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
