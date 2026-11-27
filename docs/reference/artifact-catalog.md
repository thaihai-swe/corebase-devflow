# Artifact catalog and ownership

**Canonical source of operational paths:** [`shared/artifact-contracts.md`](../../shared/artifact-contracts.md). This table is a navigation aid, not a second contract. Every skill requires a separate explicit manual invocation.

| Document/output | Primary owner skill | Project location (default) |
|---|---|---|
| Project profile | `devflow-product-init` | `docs/project/project-profile.md` |
| Documentation navigation | Project maintainers | `docs/README.md` |
| Engineering standards and code design | Project maintainers | `docs/project/engineering-conventions.md`, `docs/project/code-design.md` |
| Shared terminology | Project maintainers; knowledge findings remain separate | `docs/project/glossary.md` |
| Optional tool-provider setup | Project maintainers | `docs/project/tool-providers.md` |
| Product baseline and discovery | `devflow-product-discover`, `devflow-product-define` | `docs/product/`, conditional project-wide `docs/requirements/` |
| Project-wide requirements | `devflow-product-define` when explicitly requested and applicable | `docs/requirements/software-requirements.md` |
| Shared design navigation and component designs | Project maintainers / designated design owners | `docs/design/design-overview.md`, `docs/design/component-designs/` |
| Architecture and ADR | `devflow-architecture-design`, `devflow-architecture-decision` | `docs/architecture/` |
| Optional roadmap | `devflow-planning-roadmap` | `docs/delivery/milestone-roadmap.md` |
| Work requirements and ACs | `devflow-engineering-specify` | `{work-root}/requirements.md` |
| Technical design | `devflow-engineering-design` | `{work-root}/technical-design.md` |
| Test specification | `devflow-engineering-tests` | `{work-root}/test-specification.md` |
| Task plan | `devflow-development-tasks` | `{work-root}/implementation-tasks.json` |
| Execution and verification state | implementation and verification skills own their fields | `{work-root}/implementation-tasks.json` |
| Verification report | `devflow-quality-verify` | `{work-root}/verification-report.md` |
| Optional milestone plan and scoped requirements | `devflow-planning-milestone` | `{milestone-root}/milestone-plan.md`; `milestone-requirements.md` only if needed |
| Optional milestone verification | `devflow-quality-release` | `{milestone-root}/milestone-verification.md` |
| Release readiness | `devflow-quality-release` | `artifacts/releases/{release-id-and-name}/release-readiness.md` |
| Durable finding | `devflow-system-knowledge` | `docs/project/memory/` |
| Kit diagnostics | `devflow-system-maintain` | `docs/project/maintenance/{work_id}/skill-diagnostics.md` |

`{work-root}` is `artifacts/{work-id-and-name}`; `{milestone-root}` is `artifacts/milestones/{milestone-id-and-name}`. Work IDs such as `FEAT-001`, `BUG-001`, and `EN-001` are independent of milestones. Preserve existing IDs and authoritative project conventions. Optional evidence lives under `{work-root}/evidence/` when useful.

The specify skill can create standalone requirements without a milestone plan or a project SRS. An existing applicable project baseline must still be read. Create only applicable records as work occurs, not placeholder stages. Milestone records reference work paths without owning or moving them. Release readiness is independent of milestone closure and is not an approval. See [verification workflow](../workflows/verification-workflow.md).

## Template-to-skill correspondence

For default project foundation documents, obtain the complete source name → installed path → maintaining workflow map from `runtime/devflow_runtime/common.py` (`PROJECT_DOCUMENTS`). The source contents are the 11 top-level Markdown files in `workspace-assets/project-foundation/`; provider guidance in its `providers/` subtree is not installed by default.

For on-demand work, use the selected skill's `references/contract.json` **output path**, not the directory of its template. Its `templates/` directory is a drafting pattern and should not be installed as an authoritative document before the skill is invoked. The skill's `procedure.md` and quality checklist determine the required content and checks. If these disagree about whether a file is mandatory, classify it as a contract defect and reconcile before making a completion claim.

The practical boundary is: a project-wide SRS is conditional, a standalone work item can begin with work requirements alone, a task YAML is canonical when applicable, and no downstream stage can transform a placeholder or planned test into evidence.

## Artifact classes

The default foundation retains 11 project-document templates. Their exact installed paths are shown in [target project structure](target-project-structure.md). NOT_STARTED records are navigation and drafting foundations, not approved requirements or architecture. Document presence does not establish task applicability. Product and work documents link canonical requirement/decision IDs rather than copying their full content. Conditional roadmap and provider starters are retained even when unused; conditional work artifacts are not precreated.

Canonical: applicable requirements, design, tests, task YAML and independent verification report. Conditional: project baselines, ADRs, milestone/release reports, and explicitly enabled project gate configuration. Derived: context projections, impact output and gate aggregation; these are not authoritative task ledgers. Evidence: immutable logs, CI artifacts, authorization/evaluation receipts and historical report snapshots referenced by canonical artifacts. Historical: legacy Markdown task plans and implementation records retained by explicit migration. Obsolete active templates: the former Markdown task plan and implementation-record template; new work must not generate them. See the normative [artifact contract](../../shared/artifact-contracts.md) and [migration rules](../../shared/task-workflow.md).

The work requirements may include one optional `devflow-requirement-delta-json` block for exact proposed changes to the current SRS. This is a component of the existing work record, not a new mandatory file. Optional reconciliation metadata points to actual review records and the observed target digest. Refer to the shared artifact contract for supported formats.

Markdown templates are coverage guides under the shared **Minimum useful engineering artifacts** rule. Omit genuinely optional sections, preserve applicable decision coverage and evidence, and retain canonical YAML schemas.
