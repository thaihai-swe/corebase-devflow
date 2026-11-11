---
name: devflow-development-implement
description: Implement approved work and collect actual test evidence using the host tools available.


---

# devflow-development-implement

## When to use

User explicitly authorizes implementing a selected ready task or bounded software change.

**Do not use for:** Do not perform unrelated refactors, invent test results or auto-invoke verification.

## Responsibility and boundaries

This skill owns `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/implementation-record.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Apply the existing `.corebase-devflow/shared/context-selection.md` rules. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Verify explicit user authorization, selected task scope, source revision and applicable design, planned tests and security constraints.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/implementation-record.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-quality-verify. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
