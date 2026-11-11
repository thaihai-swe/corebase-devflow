---
name: devflow-quality-verify
description: Assess observed evidence for feature, feature or milestone acceptance; never manufacture test results.


---

# devflow-quality-verify

## When to use

User requests independent review of a selected implementation against acceptance criteria and engineering rules.

**Do not use for:** Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.

## Responsibility and boundaries

This skill owns `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/verification-report.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Freeze selected work ID, target revision and dirty working-tree state. Identify verified implementation diff and governing AC/requirement scope.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/verification-report.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-quality-release, devflow-development-implement. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
