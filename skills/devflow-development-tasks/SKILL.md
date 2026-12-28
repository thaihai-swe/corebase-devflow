---
name: devflow-development-tasks
description: Use when explicitly asked to plan ordered implementation tasks.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [planning, tasks]
---

# devflow-development-tasks

## Purpose
Split accepted work into testable tasks in `artifacts/work/{work-id-and-name}/implementation-tasks.json`.

## Prerequisites
Accepted criteria, test specification, applicable design and any existing plan.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-development-tasks`.
3. Follow `references/procedure.md`. Ledger template: `templates/implementation-tasks.json`.

## Limitations
Do not implement changes, create a roadmap or grant approval.

## Examples
“Plan CSV exports.” Separate basic export from large-file streaming if they need distinct checks.

## Troubleshooting
If validation finds a cycle, distinguish required outputs from preferred order. Block unresolved cycles.
