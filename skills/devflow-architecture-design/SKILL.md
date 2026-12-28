---
name: devflow-architecture-design
description: Use when explicitly asked to design system boundaries and interfaces.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [architecture, interfaces]
---

# devflow-architecture-design

## Purpose
Map components, data flows and tradeoffs in `docs/architecture/overview.md`.

## Prerequisites
Canonical requirements, applicable nonfunctional constraints and any existing architecture.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/requirements/index.md --outline`.
3. Follow `references/procedure.md`. Use `templates/system-architecture.md` as the template for boundaries, dependencies and failure paths.

## Limitations
Do not plan feature implementation or treat unapproved decisions as binding.

## Examples
“Design the order processing boundary.” Show who owns order state and what happens when payment times out.

## Troubleshooting
If a requirement conflicts with an accepted ADR, validate both revisions and surface the conflict to the owner.
