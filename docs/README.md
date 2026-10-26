# Documentation navigation and authority

This directory documents the **actual** source distribution supplied for the release-preparation exercise. It is not evidence of production certification.

| Read first | Canonical location |
|---|---|
| Product, audience and limits | [Product](01-product/product-overview.md) |
| Requirements and acceptance | [Requirements](02-requirements/product-requirements.md) |
| Boundaries and architecture | [Architecture](03-architecture/architecture-overview.md) |
| Module-level designs | [Design index](04-design/README.md) |
| Lifecycle and practical scenarios | [Workflows](05-workflows/end-to-end-sdlc.md) |
| Installation and CLI | [Getting started](06-guides/getting-started.md) |
| Testing and security | [Quality](07-quality/testing-strategy.md) |
| Release criteria and operations | [Release](08-release-operations/release-readiness.md) |
| Audit of inherited documentation | [Inventory and reconciliation](DOCUMENTATION_AUDIT.md) |

## Precedence

1. Observed Python source and executed tests determine **current implementation claims**.
2. `shared/` contains intended cross-skill standards; distinguish advisory prose from runtime enforcement.
3. `skills/*/SKILL.md` and each skill's `references/`, `templates/`, `examples/` define AI procedures and artifact formats.
4. `docs/` explains behavior, usage and risks; `docs/reference-legacy/` preserves superseded draft narratives for historical reference only.
5. Proposals are explicitly labeled **planned**. A missing or unexecuted test is `NOT_RUN`, not `PASS`.

The original ZIP did **not** contain `tests/` or `pyproject.toml`; exact code-matching versions were restored from the locally available prior independent candidate and rerun. See `07-quality/validation-report.md` and `DOCUMENTATION_AUDIT.md` for provenance.

## Current workflow decision and pending tasks

- [Three Primary Development Workflows](05-workflows/three-primary-workflows.md) — feature-first, milestone-driven and brownfield; milestone planning is optional.
- [Pending Tasks](05-workflows/PENDING_TASKS.md) — authoritative discussion task list; implementation remains paused.
