# CoreBase DevFlow — Expected Target Repository Structure

**Document Status:** Proposed Standard  
**Scope:** Target repository after installing and using CoreBase DevFlow  
**Host Root:** `.agents` by default; set `--host` to a repository-relative directory such as `.claude` or `.gemini`.  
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
bash /path/to/corebase-devflow/install.sh --host .agents
```

Default behavior:

- `--target .`
- `--apply`
- `--init`

The installation automatically provisions DevFlow skills, shared operational standards, runtime files, project configuration, foundational documents, and the standard engineering workspace.

Calling `devflow-product-init` is not required for initial scaffolding.

## 3. Complete Target Repository Structure

Legend:

- `[I]` Installed and managed by the DevFlow installer; protected by the ownership manifest
- `[S]` Initialized once as a **project-owned scaffold**; subsequent upgrades preserve changes
- `[G]` Generated or updated **on demand** by a DevFlow skill, subject to review and approval
- `[P]` Existing application content; preserved, never silently rewritten during installation
- `[R]` Internal runtime/operational state; created as needed, **not** authoritative engineering documentation

The example uses `.agents` as the host root and shows both a standalone feature and a milestone-linked step. Placeholder examples are illustrative—not promises that the installer creates every file. DevFlow retains existing source-layout conventions.

```text
your-project/
│
├── README.md                                           [P] Existing project entry point
├── AGENTS.md                                           [S] Shared developer/agent project guidance
│
├── .agents/                                            [I] Host root example (default)
│   ├── skills/
│   │   ├── devflow-product-init/
│   │   │   ├── SKILL.md                                 [I]
│   │   │   ├── references/                              [I] When supplied by the skill
│   │   │   └── templates/                               [I] When supplied by the skill
│   │   ├── devflow-product-discover/                     [I]
│   │   ├── devflow-product-define/                       [I]
│   │   ├── devflow-architecture-design/                 [I]
│   │   ├── devflow-architecture-decision/               [I]
│   │   ├── devflow-planning-roadmap/                    [I]
│   │   ├── devflow-planning-milestone/                  [I]
│   │   ├── devflow-engineering-specify/                 [I]
│   │   ├── devflow-engineering-design/                  [I]
│   │   ├── devflow-engineering-tests/                   [I]
│   │   ├── devflow-development-tasks/                   [I]
│   │   ├── devflow-development-implement/               [I]
│   │   ├── devflow-quality-verify/                      [I]
│   │   ├── devflow-quality-release/                     [I]
│   │   ├── devflow-system-knowledge/                    [I]
│   │   └── devflow-system-maintain/                     [I]
│   └── shared/                                         [I] If provided by host installation
│       ├── approval-and-gates.md                        [I] Gate and review policy
│       ├── artifact-contracts.md                        [I] Standard artifact structures
│       ├── change-impact-rules.md                       [I] Invalidation and re-verification rules
│       ├── definitions-of-ready-and-done.md             [I] DOR/DOD standards
│       ├── requirement-identifiers.md                   [I] Canonical identifier taxonomy
│       ├── tool-providers-registry.json                 [I] Pre-configured provider definitions
│       ├── traceability-rules.md                        [I] Forward/backward trace matrices
│       └── workflow-and-handoffs.md                     [I] Cross-skill protocol guidance
│
├── .devflow/                                          [I/R] DevFlow-managed operational area
│   ├── devflow                                         [I] Local executable launcher
│   ├── devflow-runtime/                                [I] Managed Python runtime and templates
│   │   ├── specharness/                                [I] Internal package name, not public product name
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
│   │   │   ├── providers.py
│   │   │   ├── registry.py
│   │   │   ├── installation.py
│   │   │   ├── host.py
│   │   │   └── diagnostics.py
│   │   └── workspace-assets/                           [I] Initial scaffold templates
│   │       ├── AGENTS.md
│   │       └── project-foundation/
│   │           ├── project-context.md
│   │           ├── glossary.md
│   │           ├── code-design.md
│   │           ├── engineering-conventions.md
│   │           └── tool-providers.md
│   ├── project.json                                    [R] Durable machine-readable DevFlow metadata
│   ├── devflow-installations.json                      [I/R] Per-host managed-file ownership and hashes
│   ├── install-backups/                                [R] Replaced managed files, if any
│   ├── state/                                          [R] Internal execution/session data, if enabled
│   │   ├── sessions/                                   [R] Transient session context
│   │   ├── checkpoints/                                [R] Resumption/recovery state
│   │   └── cache/                                      [R] Rebuildable cache
│   └── .write.lock                                     [R] Temporary locking, when needed
│
├── docs/                                              [S] Durable, project-owned documentation
│   ├── README.md                                      [S] Navigation and canonical references
│   │
│   ├── 00-project/
│   │   ├── project-context.md                          [S] Project-level orientation
│   │   ├── glossary.md                                 [S] Common vocabulary
│   │   ├── code-design.md                              [S] Human + AI technical design standards
│   │   ├── engineering-conventions.md                  [S] Human + AI coding conventions
│   │   ├── tool-providers.md                           [S] Tool and MCP integration standards
│   │   ├── domains/                                    [G] Domain context, if needed
│   │   │   └── example-domain/
│   │   │       ├── glossary.md                         [G]
│   │   │       └── domain-context.md                   [G]
│   │   └── memory/                                     [S/G] Durable, source-backed engineering memory
│   │       ├── README.md                               [S] Memory conventions and navigation
│   │       ├── lessons-learned.md                      [G] Verified lessons only, on demand
│   │       └── decisions-and-findings.md               [G] Findings linked to sources, on demand
│   │
│   ├── 01-product/
│   │   ├── product-definition.md                       [S] NOT_STARTED starter, not approved PRD
│   │   └── product-requirements.md                     [G] On demand
│   │
│   ├── 02-requirements/
│   │   ├── software-requirements.md                    [G] SRS, on demand
│   │   ├── non-functional-requirements.md              [G] If required
│   │   ├── milestone-requirements/
│   │   │   └── M04-secure-tool-execution.md            [G] Example milestone requirements
│   │   └── feature-specifications/                     [S/G] Optional indexes; avoid duplicate authority
│   │
│   ├── 03-architecture/
│   │   ├── architecture-overview.md                    [G] On demand
│   │   ├── component-architecture.md                   [G] If required
│   │   ├── security-architecture.md                    [G] If required
│   │   └── decisions/
│   │       └── ADR-001-example-decision.md             [G] Example; proposed until approved
│   │
│   ├── 04-design/
│   │   └── component-designs/                          [S/G] Shared, cross-feature designs
│   │
│   ├── 05-delivery/
│   │   ├── roadmap.md                                  [G] Optional in feature-first mode
│   │   ├── development-backlog/                        [G] Optional cross-step backlog/index
│   │   └── development-steps/
│   │       └── M04-secure-tool-execution/               [G] Milestone group, on demand
│   │           ├── M04-S01-tool-descriptor.md           [G] Development step
│   │           └── M04-S02-preflight.md                 [G] Development step
│   │
│   ├── 06-quality/
│   │   ├── testing-strategy.md                         [G] Project-wide strategy
│   │   ├── test-standards.md                           [G] Shared conventions
│   │   ├── test-specifications/                        [S/G] Optional cross-feature assets/indexes
│   │   └── verification-reports/                       [S/G] Optional rollups/indexes
│   │
│   ├── 07-release-operations/
│   │   ├── release-readiness.md                        [G] Only for selected release scope
│   │   ├── compatibility.md                            [G] If required
│   │   └── runbooks/                                   [G] If required
│   │
│   └── 08-visualizations/
│       ├── system-architecture.source.md               [G] Actual self-contained Mermaid source
│       └── component-relationships.source.md           [G] One *.source.md per diagram
│
├── artifacts/                                         [S/G] Durable per-feature/per-step deliverables
│   ├── FEAT-001/                                      [G] Standalone feature, example
│   │   ├── feature-specification.md                   [G] Traceable requirements + acceptance criteria
│   │   ├── technical-design.md                        [G] Feature implementation contract
│   │   ├── test-specification.md                      [G] AC-to-test scenarios; initially NOT_RUN
│   │   ├── implementation-tasks.md                    [G] Dependencies and test links
│   │   ├── implementation-record.md                   [G] Actual changes, commands, outcomes
│   │   ├── verification-report.md                     [G] PASS/FAIL/BLOCKED/NOT_RUN + source revision
│   │   └── evidence/                                  [G] Actual results or stable evidence references
│   │       ├── README.md                              [G] Evidence index with provenance
│   │       └── test-results.json                      [G] Example tool-produced output, not scaffold
│   │
│   └── M04-S01-tool-descriptor/                        [G] Milestone-linked development step
│       ├── feature-specification.md                   [G]
│       ├── technical-design.md                        [G]
│       ├── test-specification.md                      [G]
│       ├── implementation-tasks.md                    [G]
│       ├── implementation-record.md                   [G]
│       ├── verification-report.md                     [G]
│       └── evidence/                                  [G] Evidence index, test artifacts or references
│
├── src/                                               [P] Existing application source (example)
└── tests/                                             [P/G] Existing and later executable project tests
```

**Notes:**

1. The example uses `.agents` as the host root. Set another root directory with `--host` when needed.
2. Skills retain their actual installer-provided contents. Shared guidance files are examples, not a guarantee of separately installed files.
3. Installer-managed files have manifest ownership and checksums. Existing project-owned documents and artifacts are create-once or reconciled, **never automatically replaced**. Conflicts block destructive writes; managed-file replacements can be backed up and rolled back.
4. `docs/00-project/code-design.md` is project-wide and intended for **both human developers and AI agents**; it is not owned by a single skill.
5. `docs/00-project/memory/` contains verified durable knowledge; `.devflow/state/` contains operational state. `.devflow/project.json` is persistent operational metadata, **not** a second PRD or design document.
6. `artifacts/{work-id}/test-specification.md` is the **canonical** feature/step test plan, covering acceptance criteria, preconditions, data, actions, expected outcomes and applicable positive, negative, boundary, failure, security, integration and regression cases. `test-scenarios.md` is not a parallel canonical output.
7. Planned tests are **NOT_RUN** until executed. A `PASS` requires real evidence and source revision linkage; generated prose or file existence is not test evidence.
8. No full PRD, architecture, ADR, approval, completed test results or lessons-learned content is created merely by running the installer. Skill-generated files remain subject to review.
9. Diagram sources are single self-contained `*.source.md` files with Mermaid content; do not maintain redundant `.png`, `.svg`, `.mmd` or `.drawio` source duplicates.
10. The directory tree describes intended canonical artifact destinations; not every optional path is automatically created by the current runtime. Existing adopter layout and documents take precedence.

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

Examples include installer ownership/checksums, workflow status, context fingerprints, session checkpoints, and evidence indexes. Primary test results and authoritative review records belong with the durable work artifacts.

Project-owned requirements and technical designs do not belong here.

### `docs/00-project/`

Contains project-wide orientation and standards applicable to humans and AI agents.

- `project-context.md` — repository context and verified project facts
- `glossary.md` — shared business and technical vocabulary
- `code-design.md` — software design and coding principles
- `engineering-conventions.md` — repository-specific development conventions
- `tool-providers.md` — local and external tool / MCP server declarations
- `domains/` — optional domain knowledge
- `memory/` — verified lessons and source-linked engineering findings; never a replacement for the authoritative requirements or ADRs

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

Feature-specific test specifications and verification reports belong in `artifacts/{work-id}/`; executed evidence is indexed under `artifacts/{work-id}/evidence/`.

### `docs/07-release-operations/`

Contains release-level and operational documentation, including release-readiness assessments and runbooks.

### `docs/08-visualizations/`

Contains technical diagrams.

DevFlow uses self-contained Mermaid `*.source.md` files as canonical diagram sources.

### `artifacts/`

Contains engineering outputs for standalone features and milestone-linked development steps.

Each unit of work receives its own durable artifact directory, including `test-specification.md`, `implementation-record.md`, `verification-report.md` and optional `evidence/` for executed results or stable references, for example:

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
8. Existing user-owned files must not be overwritten silently; managed installer files use a checksummed ownership manifest, conflict reporting, and safe backups/rollback.
9. Persistent project memory and work-item evidence belong under `docs/` and `artifacts/`, while temporary sessions/checkpoints/cache belong under `.devflow/state/`.
10. No `DOCUMENTATION_MANIFEST.md` is required or generated.
11. A generated document is not considered approved merely because it exists.
12. The harness must distinguish actual verification evidence from AI-reported completion.
13. The same principles apply to all three DevFlow workflows: Feature-First, Milestone-Driven, and Existing Codebase Change.

## 7. Expected Installation Outcome

Immediately after:

```bash
bash /path/to/corebase-devflow/install.sh --host .agents
```

The project should have:

- DevFlow's 16 installed skills
- Shared operational standards
- The local Python runtime and launcher
- DevFlow project and installation metadata
- Root `AGENTS.md`
- The standard engineering documentation directory structure
- Five initialized project-foundation documents
- A starter product definition
- Root `artifacts/` directory
- Project memory index under `docs/00-project/memory/`
- Installer-managed ownership manifest; optional internal state directories are created as needed

Actual requirements, architecture, roadmap, development steps, technical designs, source code, tests, and verification reports are created or updated later when the appropriate skills run.

**Core principle:** DevFlow supplies the engineering environment; the project owns its software documentation and durable evidence; individual skills create reviewed engineering deliverables; and `.devflow/` retains installer and operational state without becoming a competing documentation source.
