# CoreBase DevFlow — Expected Target Repository Structure

**Document Status:** Proposed Standard  
**Scope:** Target repository after installing and using CoreBase DevFlow  
**Supported Hosts:** Codex, Claude Code, Cursor  
**Python Requirement:** Python 3.9+ (source compatibility targeted; Python 3.9 runtime verification pending)

## 1. Purpose

This document defines the expected directory structure, file ownership, and artifact organization of a software project integrated with CoreBase DevFlow.

DevFlow must support:

- Greenfield development
- Feature-first development without milestones
- Milestone-driven development
- Existing-codebase changes
- Human developers and AI coding agents
- Non-destructive installation and upgrades

## 2. Installation

From the target project directory:

```bash
bash /path/to/corebase-devflow/install.sh --host codex
```

Default behavior:

- `--target .`
- `--apply`
- `--init`

The installation automatically provisions DevFlow skills, shared operational standards, runtime files, project configuration, foundational documents, and the standard engineering workspace.

Calling `devflow-product-init` is not required for initial scaffolding.

## 3. Complete Target Repository Structure

Legend:

- `[I]` Installed by the DevFlow installer
- `[S]` Initialized project-owned scaffold
- `[G]` Generated later by a DevFlow skill
- `[P]` Existing project-specific content, preserved during installation

```text
your-project/
│
├── README.md                                      [P]
├── AGENTS.md                                      [S]
│
├── .agents/                                       [I] Codex integration
│   ├── skills/
│   │   ├── devflow-product-init/
│   │   │   ├── SKILL.md
│   │   │   ├── references/
│   │   │   └── templates/
│   │   │
│   │   ├── devflow-product-discover/
│   │   ├── devflow-product-define/
│   │   ├── devflow-architecture-design/
│   │   ├── devflow-architecture-decision/
│   │   ├── devflow-planning-roadmap/
│   │   ├── devflow-planning-milestone/
│   │   ├── devflow-engineering-specify/
│   │   ├── devflow-engineering-design/
│   │   ├── devflow-engineering-tests/
│   │   ├── devflow-development-tasks/
│   │   ├── devflow-development-implement/
│   │   ├── devflow-quality-verify/
│   │   ├── devflow-quality-release/
│   │   ├── devflow-system-knowledge/
│   │   └── devflow-system-maintain/
│   │
│   └── shared/                                   [I]
│       ├── artifact-contracts.md
│       ├── approval-and-gates.md
│       ├── traceability-rules.md
│       └── ... other shared DevFlow rules
│
├── .devflow/                                     [I] Internal DevFlow tooling
│   ├── devflow                                    [I] Executable Bash launcher
│   ├── devflow-runtime/                           [I]
│   │   ├── specharness/                           [I] Internal Python package
│   │   │   ├── __init__.py
│   │   │   ├── __main__.py
│   │   │   ├── engine.py
│   │   │   ├── workspace.py
│   │   │   ├── artifacts.py
│   │   │   ├── context_engine.py
│   │   │   ├── session.py
│   │   │   ├── knowledge_engine.py
│   │   │   ├── workflow.py
│   │   │   ├── workflow_profiles.py
│   │   │   ├── skill_lifecycle.py
│   │   │   ├── governance.py
│   │   │   ├── assurance.py
│   │   │   ├── verification_config.py
│   │   │   ├── registry.py
│   │   │   ├── skill_installer.py
│   │   │   ├── installation.py
│   │   │   ├── host.py
│   │   │   ├── diagnostics.py
│   │   │   └── benchmark.py
│   │   │
│   │   └── workspace-assets/                      [I]
│   │       ├── AGENTS.md
│   │       └── project-foundation/
│   │           ├── project-context.md
│   │           ├── glossary.md
│   │           ├── code-design.md
│   │           └── engineering-conventions.md
│   │
│   ├── project.json                               [I] DevFlow project state
│   ├── devflow-installations.json                  [I] Installation ownership
│   └── .write.lock                                [I] Created when needed
│
├── docs/                                         [S] Project documentation
│   ├── README.md                                 [S]
│   │
│   ├── 00-project/
│   │   ├── project-context.md                     [S]
│   │   ├── glossary.md                            [S]
│   │   ├── code-design.md                         [S]
│   │   ├── engineering-conventions.md             [S]
│   │   └── domains/                               [G] Optional, on demand
│   │       └── example-domain/
│   │           ├── glossary.md                    [G]
│   │           └── domain-context.md              [G]
│   │
│   ├── 01-product/
│   │   ├── product-definition.md                  [S]
│   │   └── product-requirements.md                [G]
│   │
│   ├── 02-requirements/
│   │   ├── software-requirements.md               [G]
│   │   ├── non-functional-requirements.md         [G] If needed
│   │   ├── milestone-requirements/
│   │   │   └── M01-core-task-management.md        [G]
│   │   └── feature-specifications/                [S] Reserved/legacy-compatible
│   │
│   ├── 03-architecture/
│   │   ├── architecture-overview.md               [G]
│   │   ├── component-architecture.md             [G] If needed
│   │   ├── security-architecture.md               [G] If needed
│   │   └── decisions/
│   │       └── ADR-001-database-selection.md      [G]
│   │
│   ├── 04-design/
│   │   └── component-designs/                     [S] For shared designs
│   │
│   ├── 05-delivery/
│   │   ├── roadmap.md                             [G] Optional
│   │   └── development-steps/
│   │       └── M01-core-task-management/          [G]
│   │           ├── M01-S01-task-records.md        [G]
│   │           ├── M01-S02-task-api.md            [G]
│   │           └── M01-S03-task-lifecycle.md      [G]
│   │
│   ├── 06-quality/
│   │   ├── test-specifications/                   [S]
│   │   └── verification-reports/                  [S]
│   │
│   ├── 07-release-operations/
│   │   ├── release-readiness.md                   [G]
│   │   ├── compatibility.md                       [G] If needed
│   │   └── runbooks/                              [G] If needed
│   │
│   └── 08-visualizations/
│       ├── system-architecture.source.md          [G]
│       └── component-relationships.source.md      [G]
│
├── artifacts/                                    [S]
│   │
│   ├── FEAT-001/                                 [G] Standalone feature
│   │   ├── feature-specification.md              [G]
│   │   ├── technical-design.md                   [G]
│   │   ├── test-specification.md                 [G]
│   │   ├── implementation-tasks.md               [G]
│   │   ├── implementation-record.md              [G]
│   │   └── verification-report.md                [G]
│   │
│   └── M01-S01-task-records/                     [G] Milestone-linked work
│       ├── feature-specification.md              [G]
│       ├── technical-design.md                   [G]
│       ├── test-specification.md                 [G]
│       ├── implementation-tasks.md               [G]
│       ├── implementation-record.md              [G]
│       └── verification-report.md                [G]
│
├── src/                                          [P] Example only
└── tests/                                        [P/G] Application tests
```

**Notes:**

1. The example uses Codex. Claude Code and Cursor use `.claude/skills/` and `.cursor/skills/`, respectively.
2. Skills retain their actual installed files; not every skill must contain all possible subdirectories.
3. The `specharness` directory name is currently an internal Python package name. It does not define the public DevFlow product name or project-state location.
4. Optional and generated documents should not be created as fake completed artifacts.
5. Some filenames above illustrate the intended final project structure rather than guaranteed automatic output from the current runtime.

## 4. Folder Responsibilities

### `AGENTS.md`

Entry point for AI coding agents.

It should reference the project's engineering standards and applicable DevFlow skills.

The file is project-owned after initial creation.

### `.agents/`

Contains DevFlow skill packages and cross-skill operational guidance.

It must not become the canonical location for product requirements, application architecture, or human developer standards.

### `.devflow/`

Contains DevFlow's installed runtime and internal state.

Examples include installation ownership, workflow state, registered artifacts, context fingerprints, and execution evidence metadata.

Project-owned requirements and technical designs do not belong here.

### `docs/00-project/`

Contains project-wide orientation and standards applicable to humans and AI agents.

- `project-context.md` — repository context and verified project facts
- `glossary.md` — shared business and technical vocabulary
- `code-design.md` — software design and coding principles
- `engineering-conventions.md` — repository-specific development conventions
- `domains/` — optional domain knowledge

These documents are initialized from DevFlow defaults but become project-owned.

### `docs/01-product/`

Defines the product's purpose, scope, users, intended outcomes, and product-level requirements.

### `docs/02-requirements/`

Contains system-level requirements and, for milestone-driven projects, milestone requirements.

Detailed feature specifications are stored in root `artifacts/`.

### `docs/03-architecture/`

Contains cross-cutting and system-wide architecture, including Architecture Decision Records.

### `docs/04-design/`

Contains shared component designs that apply across multiple features or development steps.

Feature-specific technical designs belong in `artifacts/{work-id}/`.

### `docs/05-delivery/`

Contains delivery planning.

A **milestone** identifies a major delivery outcome.

A **development step** identifies a bounded deliverable contributing to that outcome.

A milestone directory groups its individual development-step documents.

Implementation tasks are not stored here by default; they belong to their feature/step artifact bundle.

### `docs/06-quality/`

Contains project-wide quality strategy, shared verification guidance, and any cross-feature test or verification assets.

Feature-specific test specifications and verification reports belong in `artifacts/{work-id}/`.

### `docs/07-release-operations/`

Contains release-level and operational documentation, including release-readiness assessments and runbooks.

### `docs/08-visualizations/`

Contains technical diagrams.

DevFlow uses self-contained Mermaid `*.source.md` files as canonical diagram sources.

### `artifacts/`

Contains engineering outputs for standalone features and milestone-linked development steps.

Each unit of work receives its own artifact directory, for example:

- `artifacts/FEAT-001/`
- `artifacts/M01-S01-task-records/`

Artifacts should be created progressively by their responsible skills, not generated as blank completed documents during installation.

## 5. Skill Artifact Ownership

| Skill | Primary output |
|---|---|
| `devflow-product-init` | Project inspection, reconciliation, and initialization validation |
| `devflow-product-discover` | Discovery findings and identified constraints |
| `devflow-product-define` | Product definition and product/software requirements |
| `devflow-architecture-design` | System architecture |
| `devflow-architecture-decision` | ADRs |
| `devflow-planning-roadmap` | Milestone roadmap |
| `devflow-planning-milestone` | Milestone requirements and development-step documents |
| `devflow-engineering-specify` | `artifacts/{work-id}/feature-specification.md` |
| `devflow-engineering-design` | `artifacts/{work-id}/technical-design.md` |
| `devflow-engineering-tests` | `artifacts/{work-id}/test-specification.md` |
| `devflow-development-tasks` | `artifacts/{work-id}/implementation-tasks.md` |
| `devflow-development-implement` | Application source/tests and implementation record |
| `devflow-quality-verify` | `artifacts/{work-id}/verification-report.md` |
| `devflow-quality-release` | Release-readiness assessment |
| `devflow-system-knowledge` | Verified project/domain knowledge |
| `devflow-system-maintain` | DevFlow configuration and integrity diagnostics |

## 6. Important Design Rules

1. Installation automatically prepares the standard engineering workspace.
2. `devflow-product-init` is optional after installation.
3. Milestones are never required for feature-first development.
4. Project standards in `docs/00-project/` serve both developers and AI agents.
5. Each skill owns its canonical artifact template.
6. Detailed engineering outputs are grouped under root `artifacts/`.
7. Development steps are nested under their parent milestone.
8. Existing user-owned files must not be overwritten silently.
9. No `DOCUMENTATION_MANIFEST.md` is required or generated.
10. A generated document is not considered approved merely because it exists.
11. The harness must distinguish actual verification evidence from AI-reported completion.
12. The same principles apply to all three DevFlow workflows: Feature-First, Milestone-Driven, and Existing Codebase Change.

## 7. Expected Installation Outcome

Immediately after:

```bash
bash /path/to/corebase-devflow/install.sh --host codex
```

The project should have:

- DevFlow's 16 installed skills
- Shared operational standards
- The local Python runtime and launcher
- DevFlow project and installation metadata
- Root `AGENTS.md`
- The standard engineering documentation directory structure
- Four initialized project-foundation documents
- A starter product definition
- Root `artifacts/` directory

Actual requirements, architecture, roadmap, development steps, technical designs, source code, tests, and verification reports are created or updated later when the appropriate skills run.

**Core principle:** DevFlow supplies the engineering environment; the project owns its software documentation; individual skills generate engineering deliverables; and the harness maintains operational state and verification evidence.
