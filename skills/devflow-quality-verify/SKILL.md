---
name: devflow-quality-verify
description: Assess observed evidence for work-item acceptance; never manufacture test results.
---

# devflow-quality-verify

## When to use

User requests independent review of a selected implementation against acceptance criteria and engineering rules.

**Do not use for:** Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.

## Responsibility and boundaries

This skill owns `artifacts/{work-id-and-name}/verification-report.md` (or the adopter project's pre-existing reconciled equivalent). It also owns only `tasks[].verification` in the canonical `implementation-tasks.yaml`. Preserve task specifications and execution fields. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for inputs and ownership. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; unresolved mandatory inputs are BLOCKED.

## Execution

Read applicable `references/procedure.md` sections for lookup; read its Work method and boundaries before changing the deliverable. Use `./.corebase-devflow/bin/corebase-devflow context` when useful. Retrieval grants no permission or approval; unavailable checks are NOT_RUN.

## Deliverable and review

Use `templates/verification-report.md` to structure the output; validate with `references/quality-checklist.md`. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval.

## Manual handoff

Suggested next skill(s): devflow-quality-release, devflow-development-implement. Return work ID, output path, source revisions, actual checks, blockers and prerequisites. Suggestion is not authorization.
