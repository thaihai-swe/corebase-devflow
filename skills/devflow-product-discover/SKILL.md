---
name: devflow-product-discover
description: Use when explicitly asked to profile a repository or research user needs.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [discovery, profiling]
---

# devflow-product-discover

## Purpose
Separate observed repository behavior from product hypotheses.

## Prerequisites
Discovery scope, repository snapshot and any existing project docs.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow doctor` (and `corebase-devflow context get --file docs/project/project-profile.md --outline` when present).
3. Follow `references/procedure.md`. For a missing, unfinished or outdated profile, use `templates/project-profile.md` for `docs/project/project-profile.md`. For requested research beyond profiling, use the `templates/discovery-report.md` template for `docs/product/discovery.md`.

## Limitations
Inventory only: reply in chat. Never replace install.sh, overwrite custom starters, edit application code, approve strategy or invent research.

## Examples
“Reconcile the profile with this repository.” Check manifests and CI before recording the build command.

## Troubleshooting
If stack detection fails, cite the missing or conflicting evidence and leave the stack unknown.
