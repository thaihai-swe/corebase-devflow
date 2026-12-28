---
name: devflow-development-implement
description: Use when explicitly asked to implement an authorized task.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [implementation, testing]
---

# devflow-development-implement

## Purpose
Change code and record actual checks.

## Prerequisites
Explicit task authorization plus a plan or authoritative bounded small-fix decision.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. For a ledger task, include `--task-id TASK_ID` on first entry. Run `corebase-devflow context assemble --work-id ID --skill devflow-development-implement`.
3. Follow `references/procedure.md`. Use `templates/execution-check.json` as the check template. Update only execution in `artifacts/work/{work-id-and-name}/implementation-tasks.json` if present.

## Limitations
Never make unrelated edits, invent results, self-verify or invoke verification.

## Examples
“Fix T001’s empty export.” Reproduce it, patch and rerun the test.

## Troubleshooting
On digest validation failure, inspect `task show` and reconcile changes before retrying.
