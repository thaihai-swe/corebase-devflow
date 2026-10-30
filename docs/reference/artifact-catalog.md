# Artifact catalog and ownership

**Canonical source of operational paths:** [`shared/artifact-contracts.md`](../../shared/artifact-contracts.md). This table is a navigation aid, not a second contract.

| Document/output | Primary owner skill | Project location (default) |
|---|---|---|
| Project profile | `devflow-product-init` | `docs/00-project/project-profile.md` |
| Product baseline and discovery | `devflow-product-discover`, `devflow-product-define` | `docs/01-product/`, `docs/02-requirements/` |
| Architecture and ADR | `devflow-architecture-design`, `devflow-architecture-decision` | `docs/03-architecture/` |
| Milestone plan | `devflow-planning-roadmap`, `devflow-planning-milestone` | `docs/05-delivery/` |
| Feature specification | `devflow-engineering-specify` | `artifacts/{work-id}/feature-specification.md` |
| Technical design | `devflow-engineering-design` | `artifacts/{work-id}/technical-design.md` |
| Test specification | `devflow-engineering-tests` | `artifacts/{work-id}/test-specification.md` |
| Task plan | `devflow-development-tasks` | `artifacts/{work-id}/implementation-tasks.md` |
| Implementation record | `devflow-development-implement` | `artifacts/{work-id}/implementation-record.md` |
| Verification report | `devflow-quality-verify` | `artifacts/{work-id}/verification-report.md` |
| Durable finding | `devflow-system-knowledge` | `docs/00-project/memory/` |

Existing project conventions override these suggested paths when they are authoritative and traceable. `devflow-quality-release` creates project-owned readiness assessment, not an approval. See [verification workflow](../05-workflows/verification-workflow.md).
