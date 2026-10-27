# Documentation Navigation and Authority

This directory documents the **actual** source distribution supplied for CoreBase DevFlow.

| Topic | Canonical Document | Primary Purpose |
|---|---|---|
| **Product Overview** | [Product](product/product-overview.md) | Problem statement, audience, capabilities, boundaries, and use cases |
| **Requirements Baseline** | [Requirements](requirements/requirements-baseline.md) | SDK user outcomes (PR-001..021) and quality requirements (NFR-01..11) |
| **Architecture Overview** | [Architecture](architecture/architecture-overview.md) | Subsystems, shared record ownership, data/control flows, trust boundaries, and known gaps |
| **Architecture Decisions** | [Decisions](architecture/decisions.md) | ADR-001 (harness scope), ADR-002 (file state), ADR-003 (skills), ADR-004 (shared state contracts) |
| **Subsystem Technical Designs** | [Subsystem Designs](design/subsystem-designs.md) | Python module designs, interfaces, persistence, and state machine |
| **Development Workflows** | [Workflows](workflows/three-primary-workflows.md) | Feature-First, Milestone-Driven, Brownfield, SDLC, handoffs, and invalidation |
| **Target Repository Structure** | [Target Repository Structure](<workflows/Expected Target Repository Structure.md>) | Standard directory layout and ownership rules for consuming projects |
| **Practical Walkthrough** | [Universal Agent Harness Guide](<workflows/CoreBase DevFlow Complete Practical Guide for Universal Agent Harness.md>) | Complete worked walkthrough across all 16 skills |
| **Skill Catalogue** | [Skill Catalogue (16 skills)](guides/skill-catalogue.md) | Complete matrix of 16 skills, triggers, deliverables, and inputs |
| **Getting Started** | [Getting Started](guides/getting-started.md) | Verification commands, target project adoption, and contributor rules |
| **Installation** | [Installation](guides/installation.md) | `install.sh` flags, layout, safety checks, and rollback |
| **CLI Reference** | [CLI Reference](guides/cli-reference.md) | Parsed CLI actions and examples |
| **Configuration** | [Configuration](guides/configuration.md) | `.devflow/project.json` fields, schema, and trust classes |
| **Troubleshooting** | [Troubleshooting](guides/troubleshooting.md) | Common errors, causes, and safe resolutions |
| **Testing Strategy** | [Testing Strategy](quality/testing-strategy.md) | Testing pyramid, acceptance criteria by scope, check semantics |
| **Security & Reliability** | [Security & Reliability](quality/security-and-reliability.md) | Threat model, safeguards, atomic writes, and disaster recovery |
| **Release Readiness** | [Release Readiness](release-operations/release-readiness.md) | Release gates, compatibility matrix, process, and maintenance runbook |
| **Release Evidence** | [Release Validation Evidence](release-operations/release-evidence.md) | Historical test snapshot and verification boundaries |
| **Milestone Maturity Plan** | [Milestone Maturity Plan](release-operations/milestone-maturity-plan.md) | M0 through M10 maturity roadmap |

## Precedence Rules

1. Observed Python source and executed tests determine **current implementation claims**.
2. `shared/` contains intended cross-skill standards; distinguish advisory prose from runtime enforcement.
3. `skills/*/SKILL.md` and each skill's `references/`, `templates/`, `examples/` define AI procedures and artifact formats.
4. Documentation explains current behavior, usage, and risks. Proposed capabilities are not production guarantees.
5. Missing or unexecuted tests are recorded as `NOT_RUN`, not `PASS`.
