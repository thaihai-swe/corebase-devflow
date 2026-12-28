---
name: devflow-engineering-investigate
description: Use when explicitly asked to diagnose a bug, regression or incident.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [debugging, incidents]
---

# devflow-engineering-investigate

## Purpose
Isolate the cause and affected callers with read-only probes. Write `artifacts/work/{work-id-and-name}/investigation.md` and redacted logs under `evidence/`.

## Prerequisites
Reported symptom, repository state and any supplied incident file.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. For new work only, run `./.corebase-devflow/bin/corebase-devflow workflow init-work --type BUG --slug NAME` (with `--from-incident PATH` if given). For both new and existing work, use the work ID to run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-investigate`.
3. Follow `references/procedure.md`. Use `templates/investigation.md` as the template for reproduction, competing hypotheses and evidence.

## Limitations
Never edit source or tests, invent a cause, grant approval or invoke another skill.

## Examples
“Investigate duplicate invoices on retry.” Compare one submission with a repeated request in an isolated test.

## Troubleshooting
If no attempt reproduces the issue, report `NOT_REPRODUCED` with validation errors or missing environment details. Leave the cause unknown.
