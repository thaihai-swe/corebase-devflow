# Artifact catalog and ownership

**Canonical source of operational paths:** [`shared/artifact-contracts.md`](../../shared/artifact-contracts.md). This table is a navigation aid, not a second contract. Every skill requires a separate explicit manual invocation.

| Document/output | Primary owner skill | Project location (default) |
|---|---|---|
| Project profile | `devflow-product-init` | `docs/project/project-profile.md` |
| Product baseline and discovery | `devflow-product-discover`, `devflow-product-define` | `docs/product/`, conditional project-wide `docs/requirements/` |
| Architecture and ADR | `devflow-architecture-design`, `devflow-architecture-decision` | `docs/architecture/` |
| Optional roadmap | `devflow-planning-roadmap` | `docs/delivery/milestone-roadmap.md` |
| Work requirements and ACs | `devflow-engineering-specify` | `{work-root}/requirements.md` |
| Technical design | `devflow-engineering-design` | `{work-root}/technical-design.md` |
| Test specification | `devflow-engineering-tests` | `{work-root}/test-specification.md` |
| Task plan | `devflow-development-tasks` | `{work-root}/implementation-tasks.md` |
| Implementation record | `devflow-development-implement` | `{work-root}/implementation-record.md` |
| Verification report | `devflow-quality-verify` | `{work-root}/verification-report.md` |
| Optional milestone plan and scoped requirements | `devflow-planning-milestone` | `{milestone-root}/milestone-plan.md`; `milestone-requirements.md` only if needed |
| Optional milestone verification | `devflow-quality-release` | `{milestone-root}/milestone-verification.md` |
| Release readiness | `devflow-quality-release` | `artifacts/releases/{release-id-and-name}/release-readiness.md` |
| Durable finding | `devflow-system-knowledge` | `docs/project/memory/` |

`{work-root}` is `artifacts/{work-id-and-name}`; `{milestone-root}` is `artifacts/milestones/{milestone-id-and-name}`. Work IDs such as `FEAT-001`, `BUG-001`, and `EN-001` are independent of milestones. Preserve existing IDs and authoritative project conventions. Optional evidence lives under `{work-root}/evidence/` when useful.

The specify skill can create standalone requirements without a milestone plan or a project SRS. An existing applicable project baseline must still be read. Create only applicable records as work occurs, not placeholder stages. Milestone records reference work paths without owning or moving them. Release readiness is independent of milestone closure and is not an approval. See [verification workflow](../workflows/verification-workflow.md).
