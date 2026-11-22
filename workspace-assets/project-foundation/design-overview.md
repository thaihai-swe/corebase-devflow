# Design Overview

Status: NOT_STARTED
Owner: project documentation index
Source: Not yet established
Approval: NOT_APPROVED

## Purpose and maintenance

Navigate shared technical designs and cross-component design principles. Architecture topology belongs in architecture-overview.md; feature technical design belongs under artifacts/. Maintainers reconcile this index; engineering-design owns work designs, not an automatic rewrite of shared documents.

Required sections contain the minimum information for review. Conditional sections need an applicability reason; do not invent content. Replace UNKNOWN with source-backed facts or retain it with an owner and next check. Record references as project-relative paths plus section/ID and revision or digest when material. Preserve existing canonical paths and identifiers.

The project owns this document and project maintainers control its review and approval. The workflow named in the `Owner:` metadata is responsible for producing or updating content within its defined scope; when the owner is a maintainer rather than a skill, a designated project maintainer performs that work. No skill invocation grants approval or authorizes another skill. Change status to DRAFT after real content is recorded; use IN_REVIEW for a review request. ACCEPTED requires a recorded authorized reviewer, decision, scope and source revision. A starter, a structural check or a retrieved excerpt never grants approval. Keep unknowns and proposed decisions distinct from confirmed facts.

## Design Scope (required)

UNKNOWN — Identify shared design areas and boundaries. Distinguish existing, proposed and obsolete designs.

## Component Design Index (required)

Link actual designs under `docs/design/component-designs/` or established equivalent paths. Do not invent components, create empty designs or duplicate work designs here.

| Design area / component | Canonical design path / section | Scope / owner | Status / source revision |
|---|---|---|---|

## Interface and data model references (conditional)

UNKNOWN — Link applicable interface contracts, data models and shared state/invariant definitions. Keep detailed contracts in their canonical designs.

## Design Constraints (required)

- System architecture: `docs/architecture/architecture-overview.md`
- Code conventions: `docs/project/code-design.md`
- Applicable architecture decision IDs and source revisions: UNKNOWN
- Shared principles and compatibility constraints: UNKNOWN

## Open Design Questions (required)

| Question | Affected designs / work IDs | Source | Decision owner / next check |
|---|---|---|---|

## Review and freshness (required)

- Index paths checked at revision: UNKNOWN
- Review decision and authority: NOT_APPROVED
- Recheck links and affected designs when an ADR, interface or data model changes.
