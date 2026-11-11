# Artifact catalog and ownership

**Canonical source of operational paths:** [`shared/artifact-contracts.md`](../../shared/artifact-contracts.md). This table is a navigation aid, not a second contract.

| Document/output | Primary owner skill | Project location (default) |
|---|---|---|
| Project profile | `devflow-product-init` | `docs/00-project/project-profile.md` |
| Product baseline and discovery | `devflow-product-discover`, `devflow-product-define` | `docs/01-product/`, `docs/02-requirements/` |
| Architecture and ADR | `devflow-architecture-design`, `devflow-architecture-decision` | `docs/03-architecture/` |
| Milestone roadmap | `devflow-planning-roadmap` | `docs/05-delivery/milestone-roadmap.md` |
| Milestone requirements | `devflow-planning-milestone` | `docs/02-requirements/milestone-requirements/` |
| Feature planning section of `feature.md` | `devflow-planning-milestone` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md` |
| Behavior section of **the same** `feature.md` | `devflow-engineering-specify` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md` |
| Technical design | `devflow-engineering-design` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/technical-design.md` |
| Test specification | `devflow-engineering-tests` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/test-specification.md` |
| Task plan | `devflow-development-tasks` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/implementation-tasks.md` |
| Implementation record | `devflow-development-implement` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/implementation-record.md` |
| Verification report | `devflow-quality-verify` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/verification-report.md` |
| Milestone plan | `devflow-planning-milestone` | `milestones/{milestone-id-and-name}/milestone-plan.md` |
| Milestone verification | `devflow-quality-release` | `milestones/{milestone-id-and-name}/milestone-verification.md` |
| Durable finding | `devflow-system-knowledge` | `docs/00-project/memory/` |

Existing project conventions override these suggested paths when they are authoritative and traceable. `devflow-quality-release` creates project-owned readiness assessment, not an approval. See [verification workflow](../05-workflows/verification-workflow.md).
