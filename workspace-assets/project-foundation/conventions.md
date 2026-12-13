---
type: Conventions
status: NOT_STARTED
owner: project maintainers
sources: []
approval: NOT_APPROVED
---

# Engineering Conventions & Code-Design Principles

## Purpose and maintenance

Record project-wide engineering standards, non-negotiable invariants (project constitution), and shared code-level design conventions with their applicable paths and evidence. System topology belongs in `docs/architecture/overview.md`; feature contracts belong in `artifacts/work/{work-id-and-name}/technical-design.md`. This is an adaptable template, not an adopted rulebook.

## Project Constitution (non-negotiable invariants)

UNKNOWN — Record 3–7 hard invariants that every feature, design, and verification pass must uphold (for example: trust boundaries, data-integrity guarantees, zero-downtime migration rules, or banned patterns). Leave `UNKNOWN` until confirmed by maintainers.

## Naming and code organization (required)

UNKNOWN — Record established naming, source/test organization, formatting and supported versions. Cite representative files; do not prescribe an unobserved technology.

## Module boundaries and interface design (required)

UNKNOWN — Describe responsibilities, coupling, permitted dependency directions, contract ownership, versioning and compatibility obligations using existing modules. Prefer the smallest coherent design; avoid speculative abstractions.

## State, data validation and error handling (required)

UNKNOWN — Identify state owners, trust-boundary validation, error propagation, recovery ownership, logging levels and sensitive-data exclusions. Surface unavailable dependencies explicitly; never embed secrets.

## Testing and review (required)

UNKNOWN — Record test layers, observable seams, deterministic fixtures, independent expected outcomes and review expectations. Link build/test commands in `docs/project/project-profile.md` and `.corebase-devflow/config/quality-gates.json` when configured.

## Security, dependencies and performance (required)

UNKNOWN — Record dependency approval/update practices, compatibility expectations, and any measured latency/throughput/resource budgets with requirement references.

## Standards Index (required)

This table is a navigation index, not independent authority. Add entries only after inspecting canonical sources. Use unique IDs, comma-separated exact paths or directory prefixes ending in `/` (`*` for global), a project-relative canonical path and its `sha256:` digest. Mark VERIFIED only after review. Recheck exceptions before reuse.

| Standard ID | Scope / paths | Canonical source | Representative code path | Status | Observed revision | Review trigger |
|---|---|---|---|---|---|---|

## Exceptions to Standards (conditional)

UNKNOWN — For an applicable exception, record scope, rationale, decision reference, authorized reviewer and expiry/review trigger.

## Review and freshness (required)

- Governing instructions: `AGENTS.md`
- Architecture constraints: `docs/architecture/overview.md`
- Unresolved standards and decision owners: UNKNOWN
- Review decision and authority: NOT_APPROVED
