---
name: devflow-development-tasks
description: Decompose an accepted technical design into dependency-ordered, verifiable engineering tasks.


---

# devflow-development-tasks

## When to use

User wants an executable implementation task plan from resolved scope, applicable design decisions and a test strategy. Existing authoritative scoped decisions can satisfy these inputs without extra files.

**Do not use for:** Do not create a second roadmap or implement changes while planning tasks.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/implementation-tasks.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Resolve scope, applicable design decisions and test-strategy evidence, ownership boundaries and approval status; handle small changes with authoritative scoped decisions rather than invented files.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/engineering-task-plan.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-development-implement. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
