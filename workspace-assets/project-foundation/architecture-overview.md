---
type: ArchitectureOverview
status: NOT_STARTED
owner: devflow-architecture-design
sources: []
approval: NOT_APPROVED
---

# Architecture & Shared Design Overview

## Purpose and maintenance

Describe the system-level architectural foundation, governing constraints, and shared cross-component design index. Code conventions belong in `docs/project/conventions.md`; feature contracts belong in `artifacts/work/{work-id-and-name}/technical-design.md`. Record observed and proposed architecture separately.

## Architectural Drivers (required)

UNKNOWN — Link governing requirements, architectural objectives, quality attributes and constraints. State how each driver will be assessed.

## System Context and Boundaries (required)

UNKNOWN — Identify actors, external systems, trust boundaries and system scope from source-backed evidence. Do not invent dependencies or diagrams.

## Components and Shared Design Index (required)

Link enduring shared component designs under `docs/architecture/components/` (created on demand) without duplicating work designs.

| Observed or proposed component | Responsibility | Data owner | Canonical design / source | Status |
|---|---|---|---|---|

## Interfaces and Data Flows (required)

UNKNOWN — Describe component relationships, dependency directions, key interfaces, data flows and external integrations. Link detailed on-demand specs (`docs/architecture/api.md`, `docs/architecture/data-model.md`, `docs/architecture/security.md`) when applicable without duplicating them.

## Operational and Failure Behavior (required)

UNKNOWN — Explain startup, normal and failure paths, recovery and security implications. Identify unresolved architectural risks.

## Deployment context (conditional)

UNKNOWN — Record verified runtime/deployment boundaries, configuration and operational constraints when relevant. Do not assume an infrastructure platform.

## Tradeoffs and Decisions (required)

UNKNOWN — Record key alternatives, rationale and consequences. Link governing ADRs under `docs/architecture/decisions/` (created on demand); proposals are not accepted decisions. Preserve history and supersession links.

## Diagram References (conditional)

UNKNOWN — Link real diagram sources under `docs/architecture/diagrams/` (created on demand). Do not fabricate diagrams to fill this section.

## Review, risks and unknowns (required)

- Requirement sources and revisions: UNKNOWN
- Code conventions: `docs/project/conventions.md`
- Known risks, unresolved boundaries and decision owners: UNKNOWN
- Authorized architecture review and evaluated revision: NOT_APPROVED
- Recheck affected shared and work-specific designs after architectural changes.
