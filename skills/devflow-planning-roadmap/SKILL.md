---
name: devflow-planning-roadmap
description: Use when explicitly asked to sequence product outcomes into milestones.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [roadmap, delivery]
---

# devflow-planning-roadmap

## Purpose
Plan dependencies and acceptance gates in `docs/delivery/roadmap.md`.

## Prerequisites
Canonical product scope plus any delivery constraints and architecture dependencies.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/product/product-definition.md --outline`.
3. Follow `references/procedure.md`. Use `templates/roadmap.md` as the template for milestone scope, sequencing and exit evidence.

## Limitations
Standalone features need no roadmap. Do not claim acceptance without evidence.

## Examples
“Sequence the offline editing rollout.” Identify what must be proven about local saves before adding sync.

## Troubleshooting
If a deadline conflicts with a dependency, validate both with their owners and flag the blocked outcome.
