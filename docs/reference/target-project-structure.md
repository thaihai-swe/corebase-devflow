# Target project structure

This is the repository **using** DevFlow, not the [DevFlow source repository](repository-layout.md). The installer adds engineering tools and project-owned starters. It does not copy the product website, its guides, diagrams or sample work into your project.

## Full installed tree

This is the complete result of installing **Full** into an empty `my-project/` for Codex: **172 files and 85 subdirectories**. For the default Foundation layout, omit every `Specialized` entry. Comments label the purpose or installation choice; they are not part of the names. Existing application files stay where they are. [Work records](#conditional-engineering-records) are not installed.

```bash
bash install.sh --target ./my-project --host codex --docs full --non-interactive
```

```text
my-project/
├── AGENTS.md                                    # Project instructions
├── artifacts/                                   # Project-owned; empty collections on install
│   ├── work/
│   ├── milestones/
│   ├── releases/
│   └── archive/
├── docs/                                        # Project-owned starters
│   ├── architecture/
│   │   ├── decisions/                           # Specialized, empty collection
│   │   ├── deployment.md                        # Specialized
│   │   ├── diagrams/                            # Specialized, empty collection
│   │   └── overview.md                          # Foundation
│   ├── delivery/                                # Specialized
│   │   ├── release-process.md                   # Specialized
│   │   └── roadmap.md                           # Specialized
│   ├── design/
│   │   ├── api-design.md                        # Specialized
│   │   ├── components/                          # Specialized, empty collection
│   │   ├── data-design.md                       # Specialized
│   │   ├── flows/                               # Specialized, empty collection
│   │   └── overview.md                          # Foundation
│   ├── engineering/
│   │   ├── code-design.md                       # Foundation
│   │   ├── conventions.md                       # Foundation
│   │   ├── performance.md                       # Specialized
│   │   ├── security.md                          # Specialized
│   │   └── testing.md                           # Foundation
│   ├── index.md                                 # Foundation
│   ├── knowledge/                               # Specialized
│   │   ├── incidents/                           # Specialized, empty collection
│   │   ├── index.md                             # Specialized
│   │   ├── lessons/                             # Specialized, empty collection
│   │   └── patterns/                            # Specialized, empty collection
│   ├── log.md                                   # Foundation
│   ├── operations/                              # Specialized
│   │   ├── deployment-guide.md                  # Specialized
│   │   └── runbooks/                            # Specialized, empty collection
│   ├── product/
│   │   ├── business-rules.md                    # Specialized
│   │   └── product-definition.md                # Foundation
│   ├── project/
│   │   ├── development-setup.md                 # Foundation
│   │   ├── glossary.md                          # Foundation
│   │   ├── project-profile.md                   # Foundation
│   │   ├── repository-map.md                    # Foundation
│   │   └── tool-providers.md                    # Specialized
│   └── requirements/
│       ├── features/                            # Specialized, empty collection
│       ├── functional-requirements.md           # Foundation
│       ├── index.md                             # Foundation
│       └── non-functional-requirements.md       # Foundation
├── .agents/                                     # Codex host
│   └── skills/                                  # 16 manually invoked skills
│       ├── devflow-architecture-decision/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── architecture-decision.md
│       ├── devflow-architecture-design/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── system-architecture.md
│       ├── devflow-development-implement/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── execution-check.json
│       ├── devflow-development-tasks/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── implementation-tasks.json
│       ├── devflow-engineering-design/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── technical-design.md
│       ├── devflow-engineering-investigate/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── investigation.md
│       ├── devflow-engineering-specify/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── requirements.md
│       ├── devflow-engineering-tests/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── test-specification.md
│       ├── devflow-planning-milestone/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       ├── milestone-plan.md
│       │       └── milestone-requirements.md
│       ├── devflow-planning-roadmap/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── roadmap.md
│       ├── devflow-product-define/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── product-requirements.md
│       ├── devflow-product-discover/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       ├── discovery-report.md
│       │       └── project-profile.md
│       ├── devflow-quality-release/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       ├── milestone-verification.md
│       │       └── release-readiness.md
│       ├── devflow-quality-verify/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── verification-report.md
│       ├── devflow-system-knowledge/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   ├── contract.json
│       │   │   └── procedure.md
│       │   └── templates/
│       │       └── knowledge-record.md
│       └── devflow-system-maintain/
│           ├── SKILL.md
│           ├── references/
│           │   ├── contract.json
│           │   └── procedure.md
│           └── templates/
│               └── skill-diagnostics.md
└── .corebase-devflow/                           # Shared foundation for all hosts
    ├── .devflow-install.lock
    ├── .gitignore
    ├── VERSION
    ├── bin/                                     # POSIX and Windows launchers
    │   ├── corebase-devflow
    │   └── corebase-devflow.cmd
    ├── config/                                  # Project-owned configuration guidance
    │   └── README.md
    ├── devflow_runtime/                         # Python runtime
    │   ├── __init__.py
    │   ├── commands.py
    │   ├── common.py
    │   ├── dashboard/                          # Offline report renderer and templates
    │   │   ├── assets/                         # dashboard.html, dashboard.css, dashboard.js
    │   │   ├── renderer.py
    │   │   ├── traceability.py
    │   │   └── workspace.py
    │   ├── context/
    │   │   ├── __init__.py
    │   │   ├── assembly.py
    │   │   ├── cli.py
    │   │   ├── formatters.py
    │   │   ├── handoff.py
    │   │   ├── metrics.py
    │   │   ├── planning.py
    │   │   ├── retrieval.py
    │   │   ├── reuse.py
    │   │   ├── sources.py
    │   │   ├── symbols.py
    │   │   └── tasks_proj.py
    │   ├── doctor.py
    │   ├── errors.py
    │   ├── frontmatter.py
    │   ├── knowledge.py
    │   ├── knowledge_trust.py
    │   ├── limits.py
    │   ├── okf.py
    │   ├── quality.py
    │   ├── tasks/
    │   │   ├── __init__.py
    │   │   ├── authorization.py
    │   │   ├── cli.py
    │   │   ├── evidence.py
    │   │   ├── execution.py
    │   │   ├── freshness.py
    │   │   ├── lifecycle.py
    │   │   ├── projections.py
    │   │   ├── schema.py
    │   │   ├── store.py
    │   │   └── verification.py
    │   ├── validators/
    │   │   ├── __init__.py
    │   │   ├── artifacts.py
    │   │   ├── check_cli.py
    │   │   ├── context_records.py
    │   │   ├── contracts.py
    │   │   ├── release.py
    │   │   └── specification.py
    │   └── workflow/
    │       ├── __init__.py
    │       ├── applicability.py
    │       ├── baseline.py
    │       ├── cli.py
    │       ├── helpers.py
    │       ├── impact.py
    │       ├── lifecycle.py
    │       ├── living_specs.py
    │       ├── overview.py
    │       ├── readiness.py
    │       ├── recovery.py
    │       ├── router.py
    │       ├── status.py
    │       ├── trace.py
    │       └── workspace.py
    ├── manifest.json                            # Installation choices and managed file hashes
    └── shared/                                  # Shared policies and schemas
        ├── policies/
        │   ├── approvals-and-done.md
        │   ├── artifact-contracts.md
        │   ├── change-impact-rules.md
        │   ├── context-selection.md
        │   ├── core-protocol.md
        │   ├── engineering-integrity.md
        │   ├── knowledge-and-freshness.md
        │   ├── quality-gates.md
        │   ├── skill-document-matrix.md
        │   ├── task-workflow.md
        │   └── workflow-and-handoffs.md
        └── schemas/
            ├── artifact-headings.json
            ├── implementation-tasks.schema.json
            ├── quality-gates.schema.json
            └── skill-contract.schema.json
```

## Installation choices

- **Shared foundation:** every selection includes the host skills, `AGENTS.md` and `.corebase-devflow/`. Claude Code uses `.claude/skills/` and OpenCode uses `.opencode/skills/` instead of `.agents/skills/`. Multiple hosts share one runtime.
- **Foundation** (`--docs foundation`, initial default): the 15 Markdown files marked `Foundation` under `docs/` and their parent directories.
- **Full** (`--docs full`): Foundation plus all `Specialized` entries, for 26 Markdown files under `docs/`. Empty collections contain no placeholder files and Git does not track empty directories.
- **Applicable** (`--docs applicable`): Foundation plus the specialized entries in each selected topic. Use the directory name under `docs/` as the topic. For example, `--topic design --topic operations` adds three documents and three empty collections. The `requirements` topic adds only `features/`.

```bash
bash install.sh --target ./my-project  # Guided menu in a terminal
bash install.sh --target ./my-project --docs foundation --non-interactive
bash install.sh --target ./my-project --docs applicable --topic design --topic operations --non-interactive
```

The manifest remembers the selection across hosts. Changing selections never removes existing files. Upgrade preserves deletions; applying again fills missing selected starters without overwriting project documents. Validation checks the selected layout. Maintain `docs/index.md` as your project changes.

### Consolidated and on-demand topics

Use `docs/index.md` for navigation and maintenance. Find journeys in product definition, constraints in non-functional requirements, system context and components in architecture overview, environments in deployment architecture, error handling in code design, and dependencies and version control in conventions. Existing separate records remain project-owned; do not migrate or duplicate them automatically.

Create separate discovery, domain model, integrations, security design, observability or troubleshooting records only when authorized and independently useful. See the reading matrix below for paths and content.

### What a starter establishes

- Engineering practices and checklists are recommendations, not project policy. Cite local standards, approved exceptions and their scope separately.
- The installer checks a fixed set of root file and directory names without recursively scanning the project. Project profile and repository map hints describe markers, not verified runtimes or ownership. For a regular `package.json` up to 256 KiB it lists recognized script names only. It does not copy command bodies, execute scripts or infer a passing check.
- Product, architecture and requirements prompts identify the evidence needed. They do not create project facts or approvals. `NOT_STARTED` remains until maintainers establish actual content.
- Compare existing documents with `--template-diff` and merge useful guidance manually. A new template never replaces an existing project document.

Use the [skill-to-document reading matrix](../../shared/policies/skill-document-matrix.md) to retrieve specific sections. A starter is not authority. Product explains why, requirements specify observable outcomes, architecture sets boundaries, design describes interfaces, and engineering sets implementation standards. Reference native schemas and tests rather than copying them.

## Existing projects and modular requirements

Keep established documents. Legacy `project/conventions.md`, `project/engineering-conventions.md`, `project/code-design.md`, `architecture/architecture-overview.md`, `design/design-overview.md`, `delivery/milestone-roadmap.md` and `project/memory/index.md` take the place of their new equivalents. Reconcile conflicting paths manually.

The logical SRS is routed by `requirements/index.md`. Keep one declaration per REQ ID. Legacy `product/requirements.md` or `requirements/software-requirements.md` remains the primary baseline if present. A delta updates one document per reviewed operation. Set `target` to its project-relative path, e.g. `docs/requirements/features/orders.md`, and `base_digest` to that file’s SHA-256. Omit `target` only for an unambiguous primary baseline. Never use a navigation index as approval.

## Conditional engineering records

Every install initializes the same four directories, regardless of document selection or host. The configured `artifacts_root` can relocate this tree, not change its internal layout. The examples inside these directories are created only as needed by explicitly selected operations.

```text
artifacts/
├── work/                          # Active standalone work items
│   └── FEAT-001-session-timeout/  # {work-id-and-name}; standalone
│       ├── investigation.md       # When applicable
│       ├── requirements.md
│       ├── technical-design.md
│       ├── test-specification.md
│       ├── implementation-tasks.json
│       ├── verification-report.md
│       └── evidence/              # Optional actual logs or evidence links
├── archive/                       # Archived completed work items
├── milestones/                    # Optional milestone records
│   └── M1-core-runtime/
│       ├── milestone-plan.md
│       ├── milestone-requirements.md  # Only when needed
│       └── milestone-verification.md
└── releases/                      # Independent of milestones
    └── R1-first-release/
        └── release-readiness.md
```

The tree shows possible outputs, not files to scaffold in advance. Only direct `work/{ID}-{slug}/` children are active. An ID uses `FEAT`, `BUG` or `EN` and a number padded to at least three digits, e.g. `FEAT-001`. The slug starts with a lowercase ASCII letter or digit and contains only those characters and hyphens (maximum 61 characters). IDs are unique across active and archived work and are never recycled. Adding or changing milestone membership does not rename the work ID or move its folder.

For standalone work, manually invoke `devflow-engineering-specify` first to create `artifacts/work/{work-id-and-name}/requirements.md`. Read a project SRS if one exists and applies. Do not invent a project-wide SRS, roadmap, or milestone as a prerequisite. Select the shortest safe flow from the applicable requirements, risks, and existing evidence.

Milestone plans reference canonical work paths and dependencies. They do not own work folders or duplicate work requirements. A milestone-specific requirements record is optional; project-wide requirements belong in the applicable SRS records. Milestone verification assesses the selected scope and integration evidence. Release readiness is a separate assessment in `artifacts/releases/{release-id-and-name}/release-readiness.md`; it can reference work and milestone reports without requiring a milestone.

Noncanonical folders are never used as alternate workspaces. [Reconcile existing work](../guides/installation-and-setup.md#reconcile-a-noncanonical-workspace) with the owner; move completed items to `artifacts/archive/` only after `corebase-devflow workflow archive-check --work-id ID` and explicit owner approval. Archive checks block direct references to the active path in other work requirements, milestone plans and requirements, and release readiness records. Inspect other links and external consumers separately; no historical evidence is rewritten.

## Structure invariants for adoption

`docs/` stores durable project-wide truth; `artifacts/work/{work-id-and-name}/` stores scoped requirements, design, tests, task state and evidence. Optional `artifacts/milestones/` and `artifacts/releases/` reference work IDs and do not own or copy feature records. Host-specific skill folders and `.corebase-devflow/` remain installer-managed, while existing application source/test directories retain their native layout. A new read-only `check --work-id` command lives in the managed runtime; it creates no additional project folder or canonical artifact. Application source and test locations are independent of the workspace layout.

## Living specifications and derived context

The requirements index points to applicable SRS records. Proposed and historical deltas belong in the current work folder's `requirements.md`; review and execution evidence use the existing work records. Derived receipts and index metadata stay under the optional managed cache, not under `docs/`. The source kit's CI workflow and regression tests are maintainer-only and are not installed into adopter projects.

## Runtime footprint and ownership

Install only the skills, shared contracts and explicit runtime allowlist defined by the installer. Maintainer tests, architecture illustrations, and CI configuration remain in the source kit; release builders are not bundled. A second installed host has its own skill discovery path but shares the managed runtime. Do not remove compatibility entry points or cached handoffs as a blanket cleanup; derived caches may be discarded when no longer needed, while canonical project documents and evidence must be preserved. Direct source selection and compact transport add no generated files or project directories.
