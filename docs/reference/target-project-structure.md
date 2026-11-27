# Target project structure — artifact-first work

CoreBase DevFlow combines an engineering harness, a project documentation/template kit and a context harness. This is the default for an empty project, not an instruction to rearrange application code or established documentation. Installation creates missing project knowledge starters and an empty `artifacts/` root. Each skill requires a separate explicit user invocation.

## Default foundation

```text
target-project/
├── AGENTS.md
├── .agents/skills/                 # Codex when selected
├── .claude/skills/                 # Claude when selected
├── .corebase-devflow/              # Managed stdlib runtime (zero third-party deps)
│   ├── bin/
│   │   ├── corebase-devflow        # POSIX launcher
│   │   └── corebase-devflow.cmd    # Windows launcher
│   ├── runtime/devflow_runtime/    # Pure-stdlib Python 3.9+ package
│   ├── shared/                     # Shared contracts, headings & schemas
│   ├── VERSION                     # Installed kit version metadata
│   ├── .gitignore                  # Ignores local.json machine overrides
│   ├── paths.json                  # Optional custom docs/artifacts root map
│   └── manifest.json               # Managed-file SHA-256 ownership, not task state
├── docs/                          # Stable project knowledge
│   ├── README.md
│   ├── project/
│   │   ├── project-profile.md
│   │   ├── engineering-conventions.md
│   │   ├── code-design.md
│   │   ├── glossary.md
│   │   ├── tool-providers.md       # All providers disabled by default
│   │   └── memory/                # Empty until source-backed findings exist
│   ├── product/product-definition.md
│   ├── requirements/software-requirements.md  # Applicability not established
│   ├── architecture/
│   │   ├── architecture-overview.md
│   │   ├── decisions/             # Empty
│   │   └── diagrams/              # Empty
│   ├── design/
│   │   ├── design-overview.md
│   │   └── component-designs/     # Empty
│   └── delivery/milestone-roadmap.md  # Optional planning, initially unused
├── artifacts/                     # Empty; no sample work or delivery folders
└── <existing application code and tests>
```

All 11 documentation starters have NOT_STARTED status and NOT_APPROVED review state. The root AGENTS.md supplies general instructions, not project facts. `workspace-assets/project-foundation/` supplies the document contents; `runtime/devflow_runtime/common.py` maps their destinations and maintaining workflows. Provider guides remain optional source/release templates under the foundation's `providers/` subdirectory and are not installed by default.

Existing documents are never overwritten. A partial foundation using default paths receives only missing documents. Numbered documentation or unrecognized Markdown outside supported extension areas suppresses foundation creation; the installer reports a reconciliation path instead of choosing document authority. Supported extensions include memory, provider/domain/maintenance notes, ADRs, architecture diagrams, shared component designs and legacy delivery steps. Inspect the reported layout before owner-approved reconciliation. Use `--no-init` for any custom layout or intentional omission. Default `--init` fills missing starters on reapply, including deleted ones; `--no-init` preserves their absence. No project document enters the managed manifest.

## Conditional engineering records

The following are examples of records created only when needed by an explicitly invoked workflow. Installation creates none of them.

```text
artifacts/
├── FEAT-001-session-timeout/   # {work-id-and-name}; standalone
│   ├── requirements.md
│   ├── technical-design.md
│   ├── test-specification.md
│   ├── implementation-tasks.json
│   ├── verification-report.md
│   └── evidence/              # Optional actual logs or evidence links
├── archive/                   # Optional archived completed work items
├── milestones/                # Optional coordination, created on demand
│   └── M1-core-runtime/
│       ├── milestone-plan.md
│       ├── milestone-requirements.md  # Only when needed
│       └── milestone-verification.md
└── releases/                  # Independent of milestones
    └── R1-first-release/
        └── release-readiness.md
```

The tree shows possible outputs, not files to scaffold in advance. Use independent IDs such as `FEAT-001`, `BUG-001`, and `EN-001`; preserve established project IDs, including IDs that use an older convention. Adding or changing milestone membership does not rename the work ID or move its folder.

For standalone work, manually invoke `devflow-engineering-specify` first to create `artifacts/{work-id-and-name}/requirements.md`. Read a project SRS if one exists and applies. Do not invent a project-wide SRS, roadmap, or milestone as a prerequisite. Select the shortest safe flow from the applicable requirements, risks, and existing evidence.

Milestone plans reference canonical work paths and dependencies. They do not own work folders or duplicate work requirements. A milestone-specific requirements record is optional; a project-wide requirements baseline remains in `docs/requirements/` when applicable. Milestone verification assesses the selected scope and integration evidence. Release readiness is a separate assessment in `artifacts/releases/{release-id-and-name}/release-readiness.md`; it can reference work and milestone reports without requiring a milestone.

Existing root `milestones/`, legacy `development-steps/`, and existing `artifacts/` content remain project-owned and unchanged by installation. Existing artifact content is not inherently legacy. Reconcile conflicting sources explicitly; move completed items to `artifacts/archive/` only after `corebase-devflow workflow archive-check --work-id ID` and explicit owner approval.

## Structure invariants for adoption

`docs/` stores durable project-wide truth; `artifacts/{work-id-and-name}/` stores scoped requirements, design, tests, task state and evidence. Optional `artifacts/milestones/` and `artifacts/releases/` reference work IDs and do not own or copy feature records. Host-specific skill folders and `.corebase-devflow/` remain installer-managed, while existing application source/test directories retain their native layout. A new read-only `check --work-id` command lives in the managed runtime; it creates no additional project folder or canonical artifact. Avoid migrating existing projects just to match the illustrative tree.

## Living specifications and derived context

No new mandatory project directories are introduced. The current SRS stays at `docs/requirements/software-requirements.md` when applicable. Proposed and historical deltas belong in the current work folder's `requirements.md`; review and execution evidence use the existing work records. Derived receipts and index metadata stay under the optional managed cache, not under `docs/`. The source kit's CI workflow and regression tests are maintainer-only and are not installed into adopter projects.

## Runtime footprint and ownership

Install only the skills, shared contracts and explicit runtime allowlist defined by the installer. Maintainer tests, architecture illustrations, and CI configuration remain in the source kit; release builders are not bundled. A second installed host has its own skill discovery path but shares the managed runtime. Do not remove compatibility entry points or cached handoffs as a blanket cleanup; derived caches may be discarded when no longer needed, while canonical project documents and evidence must be preserved. Direct source selection and compact transport add no generated files or project directories.
