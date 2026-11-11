---
name: devflow-product-init
description: Inspect, validate, and reconcile a DevFlow workspace already scaffolded by install.sh, or advise on adoption of an existing project without overwriting its content.


---

# devflow-product-init

## When to use

User requests a project inventory, DevFlow adoption check, workspace orientation or non-destructive initialization review.

**Do not use for:** Do not replace install.sh, overwrite starter files, invent a technology stack or write the PRD.

## Responsibility and boundaries

This skill owns `docs/00-project/project-profile.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Locate the project root and classify it as greenfield, brownfield or partly initialized from observable files; do not infer intent from an empty directory.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/project-profile.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-product-discover, devflow-product-define. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
