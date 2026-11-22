# Code-Design Principles

Status: NOT_STARTED
Owner: project maintainers
Source: Not yet established
Approval: NOT_APPROVED

## Purpose and maintenance

Maintain shared code-level design conventions for this project. System topology belongs in architecture-overview.md; feature contracts belong in artifacts/{work-id-and-name}/technical-design.md. These candidate principles require project review before adoption.

Required sections contain the minimum information for review. Conditional sections need an applicability reason; do not invent content. Replace UNKNOWN with source-backed facts or retain it with an owner and next check. Record references as project-relative paths plus section/ID and revision or digest when material. Preserve existing canonical paths and identifiers.

The project owns this document and project maintainers control its review and approval. The workflow named in the `Owner:` metadata is responsible for producing or updating content within its defined scope; when the owner is a maintainer rather than a skill, a designated project maintainer performs that work. No skill invocation grants approval or authorizes another skill. Change status to DRAFT after real content is recorded; use IN_REVIEW for a review request. ACCEPTED requires a recorded authorized reviewer, decision, scope and source revision. A starter, a structural check or a retrieved excerpt never grants approval. Keep unknowns and proposed decisions distinct from confirmed facts.

## Module boundaries and dependency direction (required)

UNKNOWN — Describe responsibilities, coupling and permitted dependency directions using existing modules. Prefer the smallest coherent design. Add an interface or layer only for an evidenced boundary; do not impose a framework or source layout.

## Interface design and public compatibility (required)

UNKNOWN — Define contract ownership, input/output types, invariants, versioning and compatibility obligations. Reference existing API decisions. Keep one canonical resolution path where the project already has one.

## State and data validation (required)

UNKNOWN — Identify state owners, permitted transitions, concurrency needs and trust-boundary validation. Keep invariants behind validated interfaces; distinguish invalid input from absent data.

## Exceptions and configuration (required)

UNKNOWN — Define error propagation, recovery ownership, configuration precedence and validation. Surface unavailable dependencies explicitly. Do not embed secrets or silently accept invalid configuration.

## Extensibility and maintainability (required)

UNKNOWN — State when reuse, composition, standard-library facilities or dependencies are appropriate. Avoid speculative abstractions. Match established naming and organization; document justified exceptions in engineering-conventions.md.

## Testability (required)

UNKNOWN — Define observable seams, deterministic fixtures and independent acceptance oracles. Prefer tests of public behavior; do not add a seam only to mirror implementation details.

## Performance considerations (conditional)

UNKNOWN — Record applicable latency, throughput or resource budgets with requirement references, measurements and tradeoffs. Do not claim performance gains without measured evidence.

## Review and references (required)

- Engineering standards: `docs/project/engineering-conventions.md`
- Architecture constraints: `docs/architecture/architecture-overview.md`
- Scoped decisions, sources and revisions: UNKNOWN
- Unresolved conventions and decision owners: UNKNOWN
- Review decision and authority: NOT_APPROVED
