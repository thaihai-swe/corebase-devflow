# External integration architecture

**Authority:** external trust boundaries. Internal host and artifact structure is in [architecture overview](architecture-overview.md) and [component contracts](component-architecture.md).

## Host boundary

`install.sh` launches Python's installer. Named host aliases resolve to project-local `.agents/` or `.claude/` directories. `skills/devflow-*` is installed beneath the host root. Shared contracts and the single runtime live under project-root `.corebase-devflow/`, independently of host discovery. The host, not DevFlow, discovers and invokes the skill, supplies models, file access and shell permission. Installation success does not demonstrate successful host discovery.

## Provider boundary

The optional registry at `shared/tool-providers-registry.json` declares selectable local tooling. Each adopter can opt into providers through `docs/project/tool-providers.md`. `runtime/devflow_runtime/providers.py` checks availability and runs explicitly selected actions only with registry trust; the launcher exposes `providers list|check|run`, and `corebase-devflow providers` preserves the maintainer entry point. It does not download, authenticate, sandbox, or automatically execute providers. Host-native MCP/tool integration is a separate capability provided by the host.

## Repository boundary

The installer may create missing project foundations; after creation those files are project-owned. The checksum manifest covers installed skills, shared contracts, runtime and dependency metadata. Generated virtual environments and project `artifacts/`, docs, source and tests are outside managed ownership; CI/reviewers are the acceptance enforcement layer.

## Compatibility claims

Python/OS portability is tested locally and CI where run. Real-host discovery, third-party provider command compatibility, complete project outcomes and authorized review require separate observed evidence. See the [installation guide](../user-guide/installation.md).
