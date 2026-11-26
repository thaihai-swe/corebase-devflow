# CoreBase DevFlow — Documentation

This is **documentation for the DevFlow kit**, not a template that is installed into adopter projects. Start with [the product overview](product/product-overview.md), [requirements](requirements/product-requirements.md), [architecture](architecture/architecture-overview.md), [design](design/skill-system-design.md), [workflow selection](workflows/workflow-overview.md), or [getting started](user-guide/getting-started.md).

| Section | Responsibility | Authoritative content |
|---|---|---|
| [Product](product/product-overview.md) | Why, users, supported outcomes, exclusions | Product intent and features |
| [Requirements](requirements/product-requirements.md) | What behavior is required | `DF-*` IDs and acceptance criteria |
| [Architecture](architecture/architecture-overview.md) | Trust boundaries and decisions | Component ownership and ADR summaries |
| [Design](design/skill-system-design.md) | How components behave | Detailed subsystem contracts |
| [Shared policies](../shared/engineering-integrity.md) | Cross-skill normative rules | Integrity, context, task ownership and approval boundaries |
| [Workflows](workflows/workflow-overview.md) | When and in what order to apply skills | Stage routing, handoffs and recovery |
| [User Guide](user-guide/getting-started.md) | How to install and operate | Commands, practical prompts, troubleshooting |
| [Reference](reference/runtime-interface.md) | Public interfaces, shared nouns and paths | Actual CLI, runtime ownership, artifact catalog and structures |

## Authority map and reconciliation rules

The hierarchy below defines *scope and responsibility*, not automatic approval precedence. See [the normative artifact authority rules](../shared/artifact-contracts.md#source-of-truth-precedence-and-conflict-handling).

| Question | Canonical owner | Explanation/navigation |
|---|---|---|
| Which foundation file is installed, where, and by whom maintained? | `runtime/common.py` → `PROJECT_DOCUMENTS` | [Installation design](design/installation-design.md), [target structure](reference/target-project-structure.md) |
| What may a selected skill consume and produce? | That skill's `references/contract.json` and `procedure.md` | [Skill design](design/skill-system-design.md), [workflow matrix](design/workflow-design.md) |
| Which cross-skill integrity and handoff policies apply? | `shared/` contracts | [Workflow overview](workflows/workflow-overview.md) |
| Who owns current project facts, acceptance and decisions? | Applicable current project-owned `docs/` and `artifacts/` records, with authorized review | [Artifact catalog](reference/artifact-catalog.md) |
| What actually passed verification or a runtime gate? | Executed evidence, canonical task state and runtime evaluation | [Validation design](design/validation-design.md) |
| What is only initial guidance or a sample? | `workspace-assets/` and skill templates | [Artifact design](design/artifact-design.md) |

**If two authorities conflict:** record the exact source/revision and owning workflow; treat the question as unresolved instead of silently copying a template or declaring approval.

## Document ownership

- Product scope, normative requirements, architecture decisions, design constraints, workflow transitions and operating guidance each live in their named section.
- Runtime skill instructions remain in [`../skills/`](../skills/); shared operational conventions remain in [`../shared/`](../shared/). Do not re-declare their procedures inside docs.
- Starter files copied to a project live in [`../workspace-assets/`](../workspace-assets/). Those are **not** maintainer specifications.
- This source repository deliberately contains **no kit-level quality, development, or release documentation section**. Acceptance checks live with [requirements](requirements/acceptance-criteria.md), validator behavior with [design](design/validation-design.md), and reusable verification procedures with [workflows](workflows/verification-workflow.md).

Claims use **implemented**, **documented**, or **not verified** precisely. Package checks do not prove AI behavior, host invocation, or human approval. See the [architecture enforcement matrix](architecture/architecture-overview.md#enforcement-and-execution-boundaries), [validation evidence tiers](design/validation-design.md#validation-evidence-tiers), and [live pilot sequence](user-guide/live-pilot-evaluation.md#minimal-reproducible-validation-sequence).


## Artifact-first adopter model

Adopter `docs/` holds stable project knowledge: project, product, conditional project-wide requirements, architecture, shared design, and optional delivery roadmap. Standalone work starts at `artifacts/{work-id-and-name}/requirements.md`, without a mandatory milestone or invented SRS. Milestone coordination and release readiness are optional, separate records. See [target structure](reference/target-project-structure.md), [artifact catalog](reference/artifact-catalog.md), and [explicit migration guidance](user-guide/migration-to-milestone-features.md). Every skill requires a separate explicit manual invocation; use the shortest safe risk-based flow.

## Full document index

### product

- [Features And Capabilities](product/features-and-capabilities.md)
- [Product Overview](product/product-overview.md)
- [Product Scope](product/product-scope.md)
- [Use Cases](product/use-cases.md)

### requirements

- [Acceptance Criteria](requirements/acceptance-criteria.md)
- [Functional Requirements](requirements/functional-requirements.md)
- [Non Functional Requirements](requirements/non-functional-requirements.md)
- [Product Requirements](requirements/product-requirements.md)

### architecture

- [Architecture Decisions](architecture/architecture-decisions.md)
- [Architecture Overview](architecture/architecture-overview.md)
- [Component Architecture](architecture/component-architecture.md)
- [Integration Architecture](architecture/integration-architecture.md)

### design

- [Artifact Design](design/artifact-design.md)
- [Context Knowledge Design](design/context-knowledge-design.md)
- [Host Integration Design](design/host-integration-design.md)
- [Installation Design](design/installation-design.md)
- [Skill System Design](design/skill-system-design.md)
- [Validation Design](design/validation-design.md)
- [Workflow Design](design/workflow-design.md)

### workflows

- [Architecture Change](workflows/architecture-change.md)
- [Brownfield Development](workflows/brownfield-development.md)
- [Bug Fix](workflows/bug-fix.md)
- [Failure And Recovery](workflows/failure-and-recovery.md)
- [Feature Development](workflows/feature-development.md)
- [Greenfield Development](workflows/greenfield-development.md)
- [Milestone Development](workflows/milestone-development.md)
- [Verification Workflow](workflows/verification-workflow.md)
- [Workflow Overview](workflows/workflow-overview.md)

### user-guide

- [Configuration](user-guide/configuration.md)
- [Context And Memory](user-guide/context-and-memory.md)
- [Getting Started](user-guide/getting-started.md)
- [Installation](user-guide/installation.md)
- [Integrations](user-guide/integrations.md)
- [Live Pilot Evaluation](user-guide/live-pilot-evaluation.md)
- [Practical Examples](user-guide/practical-examples.md)
- [Migration to Artifact-first Work](user-guide/migration-to-milestone-features.md)
- [Skill Catalog](user-guide/skill-catalog.md)
- [Skill Selection](user-guide/skill-selection.md)
- [Troubleshooting](user-guide/troubleshooting.md)

### reference

- [Runtime Interface](reference/runtime-interface.md)
- [Artifact Catalog](reference/artifact-catalog.md)
- [Glossary](reference/glossary.md)
- [Repository Structure](reference/repository-structure.md)
- [Target Project Structure](reference/target-project-structure.md)

The architecture also maintains six distinct self-contained Mermaid source diagrams under [architecture/diagrams/](architecture/diagrams/).

## Visualization sources

The canonical illustration sources under `visualization/sources/` follow the associated numbered PNGs when there is a rendered counterpart. Six redundant, renumbered Mermaid copies were removed; the original numbered sources remain authoritative. Optional PNGs are included only in the full distribution. These explanatory diagrams do not override the contracts in `skills/` and `shared/`, or constitute evidence that a workflow was executed.
