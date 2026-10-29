# CoreBase DevFlow — Documentation

This is **documentation for the DevFlow kit**, not a template that is installed into adopter projects. Start with [the product overview](01-product/product-overview.md), [requirements](02-requirements/product-requirements.md), [architecture](03-architecture/architecture-overview.md), [design](04-design/skill-system-design.md), [workflow selection](05-workflows/workflow-overview.md), or [getting started](06-user-guide/getting-started.md).

| Section | Responsibility | Authoritative content |
|---|---|---|
| [01 Product](01-product/product-overview.md) | Why, users, supported outcomes, exclusions | Product intent and features |
| [02 Requirements](02-requirements/product-requirements.md) | What behavior is required | `DF-*` IDs and acceptance criteria |
| [03 Architecture](03-architecture/architecture-overview.md) | Trust boundaries and decisions | Component ownership and ADR summaries |
| [04 Design](04-design/skill-system-design.md) | How components behave | Detailed subsystem contracts |
| [05 Workflows](05-workflows/workflow-overview.md) | When and in what order to apply skills | Stage routing, handoffs and recovery |
| [06 User Guide](06-user-guide/getting-started.md) | How to install and operate | Commands, practical prompts, troubleshooting |
| [Reference](reference/glossary.md) | Shared nouns and paths | Terminology and structures |

## Document ownership

- Product scope lives in **01**, normative kit obligations and IDs in **02**, architecture decisions in **03**, implementation/design constraints in **04**, workflow transitions in **05**, and commands/examples in **06**.
- Runtime skill instructions remain in [`../skills/`](../skills/); shared operational conventions remain in [`../shared/`](../shared/). Do not re-declare their procedures inside docs.
- Starter files copied to a project live in [`../workspace-assets/`](../workspace-assets/). Those are **not** maintainer specifications.
- This source repository deliberately contains **no kit-level quality, development, or release documentation section**. Acceptance checks live with [requirements](02-requirements/acceptance-criteria.md), validator behavior with [design](04-design/validation-design.md), and reusable verification procedures with [workflows](05-workflows/verification-workflow.md).

Claims use **implemented**, **documented**, or **not verified** precisely. Package checks do not prove AI behavior, host invocation, or human approval.


## Full document index

### 01-product

- [Features And Capabilities](01-product/features-and-capabilities.md)
- [Product Overview](01-product/product-overview.md)
- [Product Scope](01-product/product-scope.md)
- [Use Cases](01-product/use-cases.md)

### 02-requirements

- [Acceptance Criteria](02-requirements/acceptance-criteria.md)
- [Functional Requirements](02-requirements/functional-requirements.md)
- [Non Functional Requirements](02-requirements/non-functional-requirements.md)
- [Product Requirements](02-requirements/product-requirements.md)

### 03-architecture

- [Architecture Decisions](03-architecture/architecture-decisions.md)
- [Architecture Overview](03-architecture/architecture-overview.md)
- [Component Architecture](03-architecture/component-architecture.md)
- [Integration Architecture](03-architecture/integration-architecture.md)

### 04-design

- [Artifact Design](04-design/artifact-design.md)
- [Context Knowledge Design](04-design/context-knowledge-design.md)
- [Host Integration Design](04-design/host-integration-design.md)
- [Installation Design](04-design/installation-design.md)
- [Skill System Design](04-design/skill-system-design.md)
- [Validation Design](04-design/validation-design.md)
- [Workflow Design](04-design/workflow-design.md)

### 05-workflows

- [Architecture Change](05-workflows/architecture-change.md)
- [Brownfield Development](05-workflows/brownfield-development.md)
- [Bug Fix](05-workflows/bug-fix.md)
- [Failure And Recovery](05-workflows/failure-and-recovery.md)
- [Feature Development](05-workflows/feature-development.md)
- [Greenfield Development](05-workflows/greenfield-development.md)
- [Milestone Development](05-workflows/milestone-development.md)
- [Verification Workflow](05-workflows/verification-workflow.md)
- [Workflow Overview](05-workflows/workflow-overview.md)

### 06-user-guide

- [Configuration](06-user-guide/configuration.md)
- [Context And Memory](06-user-guide/context-and-memory.md)
- [Getting Started](06-user-guide/getting-started.md)
- [Installation](06-user-guide/installation.md)
- [Integrations](06-user-guide/integrations.md)
- [Practical Examples](06-user-guide/practical-examples.md)
- [Skill Catalog](06-user-guide/skill-catalog.md)
- [Skill Selection](06-user-guide/skill-selection.md)
- [Troubleshooting](06-user-guide/troubleshooting.md)

### reference

- [Artifact Catalog](reference/artifact-catalog.md)
- [Glossary](reference/glossary.md)
- [Repository Structure](reference/repository-structure.md)
- [Target Project Structure](reference/target-project-structure.md)

The architecture also maintains six distinct self-contained Mermaid source diagrams under [03-architecture/diagrams/](03-architecture/diagrams/).
