# Maintainer documentation

DevFlow is a skills-only package. The host supplies context, file access, and command execution. The package does not include an engineering runtime, task database, context compiler, or acceptance gate.

## Current use

- [Installation and upgrade behavior](guides/installation.md)
- [Getting started](guides/getting-started.md)
- [Current skill catalogue](guides/skill-catalogue.md)
- [Current workflows and handoffs](workflows/three-primary-workflows.md)
- [Target project structure](<workflows/Expected Target Repository Structure.md>)
- [Troubleshooting](guides/troubleshooting.md)
- [Current package test strategy](quality/testing-strategy.md)
- [Current validation scope](release-operations/release-evidence.md)

## Preserved references

These documents describe the previous Python runtime or its design. They are not current operating instructions. They may help with a future runtime rebuild.

- Previous product overview: [product overview](product/product-overview.md); [requirements baseline](requirements/requirements-baseline.md)
- Previous architecture and design: [architecture overview](architecture/architecture-overview.md); [decisions](architecture/decisions.md); [subsystem designs](design/subsystem-designs.md)
- Previous context and configuration: [context and memory](guides/context-and-memory.md); [configuration](guides/configuration.md); [context cost](guides/context-cost.md)
- [Previous CLI reference](guides/cli-reference.md)
- [Previous Python code map](guides/python-code-map.md)
- [Previous runtime workflow](guides/runtime-workflow.md)
- [Previous security and reliability design](quality/security-and-reliability.md)
- Previous release operations: [readiness](release-operations/release-readiness.md); [maturity plan](release-operations/milestone-maturity-plan.md)
- [Previous benchmark specification](quality/empirical-benchmark-specification.md)
- [Lifecycle and architecture diagrams](architecture/diagrams/)
- [Practical skill prompts for the example Universal Agent Harness project](<workflows/CoreBase DevFlow Complete Practical Guide for Universal Agent Harness.md>)

The practical guide preserves prompts and workflow examples. The example project, milestone status, ZIP verification, and successful host execution are not independently verified facts. See its scope note before using it.

## Current executable tools

- `install.sh` and `tools/install_skills.py` install and validate package files.
- `tools/providers.py` checks or runs an explicitly selected provider action.
- `tools/check_contracts.py` checks local Markdown references.

Python 3.9 or later is required for these Python tools. The installed Markdown skills do not require Python. Provider actions are not sandboxed. Live third-party compatibility is [UNKNOWN] until tested.

Existing installations are not migrated automatically. Historical documents and diagrams do not describe the current implementation.
