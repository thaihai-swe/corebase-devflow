---
name: devflow-system-maintain
description: Use when explicitly asked to diagnose or maintain the DevFlow kit.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [maintenance, diagnostics]
---

# devflow-system-maintain

## Purpose
Check skill triggers, ownership and portability. Record findings in `docs/project/maintenance/{work_id}/skill-diagnostics.md`.

## Prerequisites
Maintenance request, affected skill or tool and current contracts for governed changes.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Installed project: `corebase-devflow doctor`. Source kit: `PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts`.
3. Follow `references/procedure.md`. Use `templates/skill-diagnostics.md` as the template for reproduction, impact and repair options.

## Limitations
Do not change the adopter application or edit managed installations as source.

## Examples
“Diagnose a missing skill after upgrade.” Compare the host layout with the installer manifest.

## Troubleshooting
If digest validation fails, identify local edits and report recovery options before any repair.
