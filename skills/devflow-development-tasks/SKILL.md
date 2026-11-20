---
name: devflow-development-tasks
description: Decompose an accepted technical design into dependency-ordered, verifiable engineering tasks.
---

# devflow-development-tasks

## When to use

User wants an executable implementation task plan from resolved scope, applicable design decisions and a test strategy. Existing authoritative scoped decisions can satisfy these inputs without extra files.

**Do not use for:** Do not create a second roadmap or implement changes while planning tasks.

## Responsibility and boundaries

This skill owns plan metadata and task specifications in `artifacts/{work-id-and-name}/implementation-tasks.yaml`. Preserve execution and verification fields. Approval decisions belong to the authorized reviewer. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/implementation-tasks.yaml` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-development-implement. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
