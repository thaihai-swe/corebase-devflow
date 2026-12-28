---
name: devflow-quality-verify
description: Use when explicitly asked to independently verify work acceptance.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [verification, evidence]
---

# devflow-quality-verify

## Purpose
Assess specification and engineering in `artifacts/work/{work-id-and-name}/verification-report.md`.

## Prerequisites
Acceptance criteria, implemented change and evidence for claimed results.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-quality-verify` with `--check`. For a ledger task, include `--task-id TASK_ID` on this first call.
3. Follow `references/procedure.md`. Write the report first (template: `templates/verification-report.md`). If `artifacts/work/{work-id-and-name}/implementation-tasks.json` exists, update only its verification fields.

## Limitations
No code changes, self-review, inferred passes or release approval.

## Examples
“Verify retries.” Check duplicate writes as well as the response.

## Troubleshooting
If revision validation fails, request evidence for the reviewed snapshot.
