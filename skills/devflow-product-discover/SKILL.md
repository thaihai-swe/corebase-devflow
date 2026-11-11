---
name: devflow-product-discover
description: Research product problems or existing repository behavior and surface evidence, constraints, unknowns and risks.


---

# devflow-product-discover

## When to use

User asks for evidence-backed discovery of an existing product, problem, workflow or codebase.

**Do not use for:** Do not approve product strategy, change implementation, or manufacture stakeholder research.

## Responsibility and boundaries

This skill owns `docs/01-product/discovery.md` (or the adopter project's pre-existing reconciled equivalent). It does not own the outputs of other DevFlow skills. **The user must explicitly invoke this skill**; no skill can automatically select or invoke another skill. Do not infer approvals, tests or deployed behavior.

## Entry and context

Read `references/contract.json` for required and conditional inputs, task-specific source roles, context expansion and output ownership. Read canonical project material selectively; distinguish intended requirements from observed code, review source freshness, and report missing or conflicting mandatory inputs as BLOCKED. Context helpers are optional and read-only.

## Execution

Follow `references/procedure.md` for the stage-specific method. Begin with: Frame explicit discovery questions, stakeholders and boundaries; identify what would count as evidence rather than treating hypotheses as findings.
Use installed `./.corebase-devflow/bin/corebase-devflow context` when bounded context discovery or assurance materially helps. The helper does not certify semantic correctness; record NOT_RUN if it is unavailable. Only execute actions permitted by the host and user.

## Deliverable and review

Use `templates/discovery-report.md` to structure the output; validate with `references/quality-checklist.md`. Preserve existing IDs and source lineage, disclose uncertainty and document evidence-backed status. The optional artifact validator is structural only.

## Manual handoff

Suggested next skill(s): devflow-product-define, devflow-engineering-specify. Supply work ID, output path, input references/revisions, actual checks, blockers and next-stage prerequisites. Suggestion is **not authorization**: every next skill requires a new explicit user invocation.
