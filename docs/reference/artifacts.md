# Artifacts & Adopter Project Structure

Canonical artifact catalog, ownership rules, and adopter repository directory layout.

## Artifact catalog and ownership

**Canonical source of operational paths:** [`shared/policies/artifact-contracts.md`](../../shared/policies/artifact-contracts.md). This table is a navigation aid, not a second contract. Every skill requires a separate explicit manual invocation.

| Document/output | Primary owner skill | Project location (default) |
|---|---|---|
| Project profile | `devflow-product-discover` | `docs/project/project-profile.md` |
| Documentation navigation | Project maintainers | `docs/README.md` |
| Engineering standards and code design | Project maintainers | `docs/project/conventions.md` |
| Shared terminology | Project maintainers; knowledge findings remain separate | `docs/project/glossary.md` |
| Optional tool-provider setup | Project maintainers | `.corebase-devflow/config/tool-providers.md` |
| Product baseline and discovery | `devflow-product-discover`, `devflow-product-define` | `docs/product/` (`discovery.md`, `product-definition.md`, conditional `requirements.md`) |
| Project-wide requirements | `devflow-product-define` when explicitly requested and applicable | `docs/product/requirements.md` |
| Shared design navigation and component designs | Project maintainers / designated design owners | `docs/architecture/overview.md`, `docs/architecture/components/` |
| Architecture and ADR | `devflow-architecture-design`, `devflow-architecture-decision` | `docs/architecture/` |
| Optional roadmap | `devflow-planning-roadmap` | `docs/delivery/milestone-roadmap.md` |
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
| Durable finding & cue index | `devflow-system-knowledge` | `docs/project/memory/{work_id}.md`, `docs/project/memory/INDEX.md` |
| Kit diagnostics | `devflow-system-maintain` | `docs/project/maintenance/{work_id}/skill-diagnostics.md` |

`{work-root}` is `artifacts/work/{work-id-and-name}`; `{milestone-root}` is `artifacts/milestones/{milestone-id-and-name}`. Work IDs such as `FEAT-001`, `BUG-001`, and `EN-001` are independent of milestones. Preserve existing IDs and authoritative project conventions. Optional evidence lives under `{work-root}/evidence/` when useful.

The specify skill can create standalone requirements without a milestone plan or a project SRS. An existing applicable project baseline must still be read. Create only applicable records as work occurs, not placeholder stages. Milestone records reference work paths without owning or moving them. Release readiness is independent of milestone closure and is not an approval. See [verification workflow](../guides/workflows.md).

### Template-to-skill correspondence

For default project foundation documents, obtain the complete source name → installed path → maintaining workflow map from `runtime/devflow_runtime/common.py` (`PROJECT_DOCUMENTS`). The source contents are the 9 top-level Markdown files in `workspace-assets/project-foundation/`; provider guidance in its `providers/` subtree is not installed by default.

For on-demand work, use the selected skill's `references/contract.json` **output path**, not the directory of its template. Its `templates/` directory is a drafting pattern and should not be installed as an authoritative document before the skill is invoked. The skill's `procedure.md` and quality checklist determine the required content and checks. If these disagree about whether a file is mandatory, classify it as a contract defect and reconcile before making a completion claim.

The practical boundary is: a project-wide SRS is conditional, a standalone work item can begin with work requirements alone, `implementation-tasks.json` is canonical when applicable, and no downstream stage can transform a placeholder or planned test into evidence.

### Artifact classes

The default foundation retains 9 project-document templates. Their exact installed paths are shown in [target project structure](artifacts.md). NOT_STARTED records are navigation and drafting foundations, not approved requirements or architecture. Document presence does not establish task applicability. Product and work documents link canonical requirement/decision IDs rather than copying their full content. Optional on-demand domain/architecture/delivery docs and work artifacts are not precreated.

Canonical: applicable requirements, design, tests, `implementation-tasks.json` and independent verification report. Conditional: project baselines, ADRs, milestone/release reports, and explicitly enabled project gate configuration. Derived: context projections, impact output and gate aggregation; these are not authoritative task ledgers. Evidence: immutable logs, CI artifacts, authorization/evaluation receipts and historical report snapshots referenced by canonical artifacts. Historical: legacy Markdown task plans and implementation records retained by explicit migration. Obsolete active templates: the former Markdown task plan and implementation-record template; new work must not generate them. See the normative [artifact contract](../../shared/policies/artifact-contracts.md) and [task workflow](../../shared/policies/task-workflow.md).

The work requirements may include one optional `devflow-requirement-delta-json` block for exact proposed changes to the current SRS. This is a component of the existing work record, not a new mandatory file. Optional reconciliation metadata points to actual review records and the observed target digest. Refer to the shared artifact contract for supported formats.

Markdown templates are coverage guides under the shared **Minimum useful engineering artifacts** rule. Omit genuinely optional sections, preserve applicable decision coverage and evidence, and retain canonical JSON schemas.

---

## Target project structure — artifact-first work

CoreBase DevFlow combines an engineering harness, a project documentation/template kit and a context harness. This is the default for an empty project, not an instruction to rearrange application code or established documentation. Installation creates missing project knowledge starters and an empty `artifacts/` root. Each skill requires a separate explicit user invocation.

### Default foundation

```text
target-project/
├── AGENTS.md                           # General engineering rules (project-owned)
├── .agents/skills/                     # Codex when selected
├── .claude/skills/                     # Claude when selected
├── .corebase-devflow/                  # Managed stdlib runtime (zero third-party deps)
│   ├── bin/
│   │   ├── corebase-devflow            # POSIX launcher
│   │   └── corebase-devflow.cmd        # Windows launcher
│   ├── devflow_runtime/                # Pure-stdlib Python 3.9+ package
│   ├── shared/
│   │   ├── policies/                   # 10 shared Markdown policies
│   │   └── schemas/                    # 5 JSON schemas & registries
│   ├── config/                         # Project-owned harness config (committed, not overwritten)
│   │   ├── tool-providers.md           # All providers disabled by default
│   │   └── quality-gates.json          # Created on demand via `quality init`
│   ├── VERSION                         # Installed kit version metadata
│   ├── .gitignore                      # Ignores local.json & disposable caches
│   ├── paths.json                      # Optional custom docs/artifacts root map
│   └── manifest.json                   # Managed-file SHA-256 ownership, not task state
├── docs/                               # Stable project knowledge (3 clean folders)
│   ├── README.md
│   ├── project/
│   │   ├── project-profile.md
│   │   ├── conventions.md              # Engineering standards & code-design principles
│   │   └── glossary.md                 # (memory/ & maintenance/ created lazily on demand)
│   ├── product/
│   │   ├── product-definition.md
│   │   └── requirements.md             # Conditional SRS (discovery.md, domain-model.md created on demand)
│   └── architecture/
│       └── overview.md                 # Architecture & shared design index (security.md, data-model.md, api.md, decisions/, diagrams/, components/ created on demand)
├── artifacts/                          # Scoped work records (4 predictable top-level folders)
│   └── work/                           # Active work items (`{FEAT|BUG|EN}-NNN-slug/`)
└── <existing application code and tests>
```

All 9 project foundation starters (7 under `docs/` plus `.corebase-devflow/config/README.md` and `.corebase-devflow/config/tool-providers.md`) have `NOT_STARTED` status and `NOT_APPROVED` review state. Optional delivery roadmaps (`docs/delivery/milestone-roadmap.md`), on-demand domain/architecture specs (`domain-model.md`, `security.md`, `data-model.md`, `api.md`), and empty subdirectories (`memory/`, `decisions/`, `diagrams/`, `components/`) are created lazily on first write by their owning skill rather than pre-scaffolded. The root `AGENTS.md` supplies general instructions, not project facts. `workspace-assets/project-foundation/` supplies the document contents; `runtime/devflow_runtime/common.py` maps their destinations and maintaining workflows. Provider guides remain optional templates under `workspace-assets/project-foundation/providers/` and are not installed by default.

Existing documents are never overwritten. A partial foundation using default paths receives only missing documents. Numbered documentation or unrecognized Markdown outside supported extension areas suppresses foundation creation; the installer reports a reconciliation path instead of choosing document authority. Supported extensions include memory, provider/domain/maintenance notes, ADRs, architecture diagrams, shared component designs and legacy delivery steps. Inspect the reported layout before owner-approved reconciliation. Use `--no-init` for any custom layout or intentional omission. Default `--init` fills missing starters on reapply, including deleted ones; `--no-init` preserves their absence. No project document enters the managed manifest.

### Conditional engineering records

The following are examples of records created only when needed by an explicitly invoked workflow. Installation creates none of them.

```text
artifacts/
├── work/                          # Active standalone work items
│   └── FEAT-001-session-timeout/  # {work-id-and-name}; standalone
│       ├── requirements.md
│       ├── technical-design.md
│       ├── test-specification.md
│       ├── implementation-tasks.json
│       ├── verification-report.md
│       └── evidence/              # Optional actual logs or evidence links
├── archive/                       # Archived completed work items
├── milestones/                    # Optional coordination, created on demand
│   └── M1-core-runtime/
│       ├── milestone-plan.md
│       ├── milestone-requirements.md  # Only when needed
│       └── milestone-verification.md
└── releases/                      # Independent of milestones
    └── R1-first-release/
        └── release-readiness.md
```

The tree shows possible outputs, not files to scaffold in advance. Use independent IDs such as `FEAT-001`, `BUG-001`, and `EN-001`; preserve established project IDs, including IDs that use an older convention. Adding or changing milestone membership does not rename the work ID or move its folder.

For standalone work, manually invoke `devflow-engineering-specify` first to create `artifacts/work/{work-id-and-name}/requirements.md`. Read a project SRS if one exists and applies. Do not invent a project-wide SRS, roadmap, or milestone as a prerequisite. Select the shortest safe flow from the applicable requirements, risks, and existing evidence.

Milestone plans reference canonical work paths and dependencies. They do not own work folders or duplicate work requirements. A milestone-specific requirements record is optional; a project-wide requirements baseline remains in `docs/requirements/` when applicable. Milestone verification assesses the selected scope and integration evidence. Release readiness is a separate assessment in `artifacts/releases/{release-id-and-name}/release-readiness.md`; it can reference work and milestone reports without requiring a milestone.

Existing root `milestones/`, legacy `development-steps/`, and existing `artifacts/` content remain project-owned and unchanged by installation. Existing artifact content is not inherently legacy. Reconcile conflicting sources explicitly; move completed items to `artifacts/archive/` only after `corebase-devflow workflow archive-check --work-id ID` and explicit owner approval.

### Structure invariants for adoption

`docs/` stores durable project-wide truth; `artifacts/work/{work-id-and-name}/` stores scoped requirements, design, tests, task state and evidence. Optional `artifacts/milestones/` and `artifacts/releases/` reference work IDs and do not own or copy feature records. Host-specific skill folders and `.corebase-devflow/` remain installer-managed, while existing application source/test directories retain their native layout. A new read-only `check --work-id` command lives in the managed runtime; it creates no additional project folder or canonical artifact. Avoid migrating existing projects just to match the illustrative tree.

### Living specifications and derived context

No new mandatory project directories are introduced. The current SRS stays at `docs/product/requirements.md` when applicable. Proposed and historical deltas belong in the current work folder's `requirements.md`; review and execution evidence use the existing work records. Derived receipts and index metadata stay under the optional managed cache, not under `docs/`. The source kit's CI workflow and regression tests are maintainer-only and are not installed into adopter projects.

### Runtime footprint and ownership

Install only the skills, shared contracts and explicit runtime allowlist defined by the installer. Maintainer tests, architecture illustrations, and CI configuration remain in the source kit; release builders are not bundled. A second installed host has its own skill discovery path but shares the managed runtime. Do not remove compatibility entry points or cached handoffs as a blanket cleanup; derived caches may be discarded when no longer needed, while canonical project documents and evidence must be preserved. Direct source selection and compact transport add no generated files or project directories.
