# CoreBase DevFlow — maintainer documentation

This is a **skills-first** kit, not an independent agent runtime. `shared/` defines operational conventions; `skills/` contains the executable host instructions.

## Product and design

- [Product scope](product/product-overview.md) and [requirements](requirements/requirements-baseline.md)
- [Architecture](architecture/architecture-overview.md), [decisions](architecture/decisions.md), [subsystem responsibilities](design/subsystem-designs.md), and [current Mermaid diagrams](architecture/diagrams/)

## Usage and workflow

- [Getting started](guides/getting-started.md), [installation and maintainer utilities](guides/installation.md), [skill catalogue](guides/skill-catalogue.md), [troubleshooting](guides/troubleshooting.md)
- [Three core workflows](workflows/three-primary-workflows.md), [target repository structure](<workflows/Expected Target Repository Structure.md>) and [Universal Agent Harness practical example](<workflows/CoreBase DevFlow Complete Practical Guide for Universal Agent Harness.md>)
- [Host-assisted context and memory guidance](guides/context-and-memory.md)

## Quality and release

- [Testing strategy](quality/testing-strategy.md), [security](quality/security-and-reliability.md), [pilot protocol](quality/host-and-pilot-validation.md), [benchmark protocol](quality/empirical-benchmark-specification.md)
- [Release readiness](release-operations/release-readiness.md), [evidence record](release-operations/release-evidence.md) and [milestone maturity](release-operations/milestone-maturity-plan.md)

Project-specific content belongs in adopter `docs/` and `artifacts/`, not in these maintainer specifications.
