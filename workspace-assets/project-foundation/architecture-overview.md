# Architecture Overview

Status: NOT_STARTED
Owner: devflow-architecture-design
Source: Not yet established
Approval: NOT_APPROVED

## Purpose and maintenance

Describe the system-level architectural foundation and governing constraints. Code conventions belong in code-design.md; feature contracts belong in work technical-design.md. Record observed and proposed architecture separately.

Required sections contain the minimum information for review. Conditional sections need an applicability reason; do not invent content. Replace UNKNOWN with source-backed facts or retain it with an owner and next check. Record references as project-relative paths plus section/ID and revision or digest when material. Preserve existing canonical paths and identifiers.

The project owns this document and project maintainers control its review and approval. The workflow named in the `Owner:` metadata is responsible for producing or updating content within its defined scope; when the owner is a maintainer rather than a skill, a designated project maintainer performs that work. No skill invocation grants approval or authorizes another skill. Change status to DRAFT after real content is recorded; use IN_REVIEW for a review request. ACCEPTED requires a recorded authorized reviewer, decision, scope and source revision. A starter, a structural check or a retrieved excerpt never grants approval. Keep unknowns and proposed decisions distinct from confirmed facts.

## Architectural Drivers (required)

UNKNOWN — Link governing requirements, architectural objectives, quality attributes and constraints. State how each driver will be assessed.

## System Context and Boundaries (required)

UNKNOWN — Identify actors, external systems, trust boundaries and system scope from source-backed evidence. Do not invent dependencies or diagrams.

## Components and Ownership (required)

| Observed or proposed component | Responsibility | Data owner | Dependency / source | Status |
|---|---|---|---|---|

## Interfaces and Data Flows (required)

UNKNOWN — Describe component relationships, dependency directions, key interfaces, data flows and external integrations. Reference detailed contracts without duplicating them.

## Operational and Failure Behavior (required)

UNKNOWN — Explain startup, normal and failure paths, recovery and security implications. Identify unresolved architectural risks.

## Deployment context (conditional)

UNKNOWN — Record verified runtime/deployment boundaries, configuration and operational constraints when relevant. Do not assume an infrastructure platform.

## Tradeoffs and Decisions (required)

UNKNOWN — Record key alternatives, rationale and consequences. Link governing ADRs under `docs/architecture/decisions/`; proposals are not accepted decisions. Preserve history and supersession links.

## Diagram References (conditional)

UNKNOWN — Link real diagram sources under `docs/architecture/diagrams/`. If Mermaid is used, retain self-contained *.source.md files. Do not fabricate diagrams to fill this section.

## Review, risks and unknowns (required)

- Requirement sources and revisions: UNKNOWN
- Known risks, unresolved boundaries and decision owners: UNKNOWN
- Authorized architecture review and evaluated revision: NOT_APPROVED
- Recheck affected shared and work-specific designs after architectural changes.
