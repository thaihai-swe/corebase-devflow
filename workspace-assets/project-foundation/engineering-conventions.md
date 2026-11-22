# Engineering Conventions

Status: NOT_STARTED
Owner: project maintainers
Source: Not yet established
Approval: NOT_APPROVED

## Purpose and maintenance

Record project-wide engineering standards with their applicable paths and evidence. Keep code design detail in code-design.md and feature decisions under artifacts/. This is an adaptable template, not an adopted rulebook.

Required sections contain the minimum information for review. Conditional sections need an applicability reason; do not invent content. Replace UNKNOWN with source-backed facts or retain it with an owner and next check. Record references as project-relative paths plus section/ID and revision or digest when material. Preserve existing canonical paths and identifiers.

The project owns this document and project maintainers control its review and approval. The workflow named in the `Owner:` metadata is responsible for producing or updating content within its defined scope; when the owner is a maintainer rather than a skill, a designated project maintainer performs that work. No skill invocation grants approval or authorizes another skill. Change status to DRAFT after real content is recorded; use IN_REVIEW for a review request. ACCEPTED requires a recorded authorized reviewer, decision, scope and source revision. A starter, a structural check or a retrieved excerpt never grants approval. Keep unknowns and proposed decisions distinct from confirmed facts.

## Naming and code organization (required)

UNKNOWN — Record established naming, source/test organization, formatting and supported versions. Cite representative files; do not prescribe an unobserved technology.

## Error handling and logging (required)

UNKNOWN — Define error ownership, propagation, recovery and diagnostic conventions. State log levels, sensitive-data exclusions and operational use where applicable.

## Testing and review (required)

UNKNOWN — Record test layers, independent expected outcomes, fixture practices and review expectations. Link build/test commands in project-profile.md and any explicitly reviewed quality-gate configuration; documentation does not authorize commands.

## Security and dependencies (required)

UNKNOWN — Record trust-boundary validation, secret handling, dependency approval/update practices and compatibility expectations. Link existing security policies without copying them.

## Documentation expectations (required)

UNKNOWN — Define which behavior changes require documentation updates, reference/ID conventions, reviewer responsibilities and freshness checks. Keep canonical requirements and decisions in their owning documents.

## Standards Index (required)

This table is a navigation index, not independent authority. Add entries only after inspecting canonical sources. A technology standard applies only to confirmed technology and scope; missing entries remain UNKNOWN.

| Standard ID | Scope / paths | Canonical source | Representative code path | Status | Observed revision | Review trigger |
|---|---|---|---|---|---|---|

## Exceptions to Code Design Standards (conditional)

UNKNOWN — For an applicable exception, record scope, rationale, decision reference, authorized reviewer and expiry/review trigger. Do not infer acceptance from existing code.

## Review and freshness (required)

- Governing instructions: `AGENTS.md`
- Related design conventions: `docs/project/code-design.md`
- Unresolved standards and decision owners: UNKNOWN
- Review decision and authority: NOT_APPROVED
