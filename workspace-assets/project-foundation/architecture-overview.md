# Architecture & Shared Design Overview

<!-- devflow:starter -->

Explain system boundaries and the reasons for them. Link detailed flows in design and coding standards in engineering rather than repeating them.

## Architectural Drivers (required)

Cite governing requirements and constraints. Explain which trade-offs they force, what alternatives were considered and where the decision is recorded.

## System Context and Boundaries (required)

Identify actors, external systems and excluded responsibilities. For each boundary crossing, describe the data, direction, purpose and trust assumptions. Link authoritative contracts and diagrams.

## Components and Shared Design Index (required)

Map each component to its responsibility, ownership source, public contracts and dependencies. Trace important flows and impacts of unavailable dependencies. Link native specifications and detailed component designs.

## Decision applicability

Link the governing ADR for each affected boundary. Check its scope, status and any superseding decision before reuse. If two decisions conflict, identify the owner and unresolved choice; do not choose by file date.

## Architecture review

Trace one important flow across boundaries. Check dependency direction, data ownership, trust assumptions and behavior when a component is unavailable. Compare diagrams with source and deployment evidence; distinguish current structure from proposals.
