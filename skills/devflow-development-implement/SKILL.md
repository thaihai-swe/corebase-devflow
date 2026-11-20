---
name: devflow-development-implement
description: Implement approved work and collect actual test evidence using the host tools available.
---

# devflow-development-implement

## When to use

User explicitly authorizes implementing a selected ready task or bounded software change.

**Do not use for:** Do not perform unrelated refactors, invent test results or auto-invoke verification.

## Responsibility and boundaries

This skill owns only `tasks[].execution` in `artifacts/{work-id-and-name}/implementation-tasks.yaml`. Planning fields belong to tasks; verification fields belong to verify. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/execution-check.json` for observed check receipts and the deterministic task runtime to update execution fields; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-quality-verify. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
