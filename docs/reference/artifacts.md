# Artifact catalog

Artifact ownership, templates and project records.

## Artifact catalog and ownership

**Canonical source of operational paths:** [`shared/policies/artifact-contracts.md`](../../shared/policies/artifact-contracts.md). This table is a navigation aid, not a second contract. Every skill requires a separate explicit manual invocation.

| Document/output | Primary owner skill | Project location (default) |
|---|---|---|
| Project profile | `devflow-product-discover` | `docs/project/project-profile.md` |
| Documentation navigation | Project maintainers | `docs/README.md` |
| Engineering standards and code design | Project maintainers | `docs/engineering/conventions.md` |
| Shared terminology | Project maintainers; knowledge findings remain separate | `docs/project/glossary.md` |
| Product baseline and discovery | `devflow-product-discover`, `devflow-product-define` | `docs/product/` (`discovery.md`, `product-definition.md`) |
| Project-wide requirements | `devflow-product-define` when explicitly requested and applicable | `docs/requirements/index.md` and referenced declarations |
| Shared design navigation and component designs | Project maintainers / designated design owners | `docs/architecture/overview.md`, `docs/architecture/components/` |
| Architecture and ADR | `devflow-architecture-design`, `devflow-architecture-decision` | `docs/architecture/` |
| Optional roadmap | `devflow-planning-roadmap` | `docs/delivery/roadmap.md` |
| Bug / incident investigation | `devflow-engineering-investigate` | `{work-root}/investigation.md` (optional) |
| Work requirements and ACs | `devflow-engineering-specify` | `{work-root}/requirements.md` |
| Technical design | `devflow-engineering-design` | `{work-root}/technical-design.md` |
| Test specification | `devflow-engineering-tests` | `{work-root}/test-specification.md` |
| Task plan | `devflow-development-tasks` | `{work-root}/implementation-tasks.json` |
| Execution and verification state | implementation and verification skills own their fields | `{work-root}/implementation-tasks.json` |
| Verification report | `devflow-quality-verify` | `{work-root}/verification-report.md` |
| Optional milestone plan and scoped requirements | `devflow-planning-milestone` | `{milestone-root}/milestone-plan.md`; `milestone-requirements.md` only if needed |
| Optional milestone verification | `devflow-quality-release` | `{milestone-root}/milestone-verification.md` |
| Release readiness | `devflow-quality-release` | `artifacts/releases/{release-id-and-name}/release-readiness.md` |
| Durable finding & cue index | `devflow-system-knowledge` | `docs/knowledge/lessons/{work_id}.md`, `docs/knowledge/INDEX.md` |
| Kit diagnostics | `devflow-system-maintain` | `docs/project/maintenance/{work_id}/skill-diagnostics.md` |

`{work-root}` is `artifacts/work/{work-id-and-name}`; `{milestone-root}` is `artifacts/milestones/{milestone-id-and-name}`. Work IDs such as `FEAT-001`, `BUG-001`, and `EN-001` are independent of milestones. Active and archived work share one ID namespace. Only `work/{ID}-{slug}/` under the configured artifact root is active. Optional evidence lives under `{work-root}/evidence/` when useful.

The specify skill can create standalone requirements without a milestone plan or a project SRS. An existing applicable project baseline must still be read. Create only applicable records as work occurs, not placeholder stages. Milestone records reference work paths without owning or moving them. Release readiness is independent of milestone closure and is not an approval. See [verification workflow](../guides/workflows.md).

### Template-to-skill correspondence

For optional project foundation documents, obtain the complete source name → installed path → maintaining workflow map from `runtime/devflow_runtime/common.py` (`PROJECT_DOCUMENTS`). The source contents are the mapped top-level Markdown files in `workspace-assets/project-foundation/`.

For on-demand work, use the selected skill's `references/contract.json` **output path**, not the directory of its template. Its `templates/` directory is a drafting pattern and should not be installed as an authoritative document before the skill is invoked. The skill's `procedure.md` and quality checklist determine the required content and checks. If these disagree about whether a file is mandatory, classify it as a contract defect and reconcile before making a completion claim.

The practical boundary is: a project-wide SRS is conditional, a standalone work item can begin with work requirements alone, `implementation-tasks.json` is canonical when applicable, and no downstream stage can transform a placeholder or planned test into evidence.

### Artifact classes

The optional foundation supplies project-document templates. NOT_STARTED records are navigation and drafting foundations, not approved requirements or architecture. Document presence does not establish task applicability. Product and work documents link canonical requirement/decision IDs rather than copying their full content. Optional on-demand domain/architecture/delivery docs and work artifacts are not precreated.

Canonical: applicable requirements, design, tests, `implementation-tasks.json` and independent verification report. Conditional: project baselines, ADRs, milestone/release reports, and explicitly enabled project gate configuration. Derived: context projections, impact output and gate aggregation; these are not authoritative task ledgers. Evidence: immutable logs, CI artifacts, authorization/evaluation receipts and historical report snapshots referenced by canonical artifacts. Historical: legacy Markdown task plans and implementation records retained by explicit migration. Obsolete active templates: the former Markdown task plan and implementation-record template; new work must not generate them. See the normative [artifact contract](../../shared/policies/artifact-contracts.md) and [task workflow](../../shared/policies/task-workflow.md).

The work requirements may include one optional `devflow-requirement-delta-json` block for exact proposed changes to the current SRS. This is a component of the existing work record, not a new mandatory file. Optional reconciliation metadata points to actual review records and the observed target digest. Refer to the shared artifact contract for supported formats.

Markdown templates are coverage guides under the shared **Minimum useful engineering artifacts** rule. Omit genuinely optional sections, preserve applicable decision coverage and evidence, and retain canonical JSON schemas.

---

## Target project structure — artifact-first work

See [Target project structure](target-project-structure.md) for installed starters, earlier paths and on-demand work records.
