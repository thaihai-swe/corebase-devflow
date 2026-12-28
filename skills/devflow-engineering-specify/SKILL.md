---
name: devflow-engineering-specify
description: Use when explicitly asked to define work scope and acceptance criteria.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [requirements, acceptance]
---

# devflow-engineering-specify

## Purpose
Specify behavior and constraints in `artifacts/work/{work-id-and-name}/requirements.md`.

## Prerequisites
Explicit objective, applicable governing requirements and current behavior for changes.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. For new work, initialize once as described in `references/procedure.md`. Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-specify`.
3. Follow `references/procedure.md`. Requirements template: `templates/requirements.md`.

## Limitations
No implementation prescriptions or inferred approvals.

## Examples
Replace “Auth works” with `AC-001: POST /tokens with an expired refresh token returns HTTP 401 and error code TOKEN_EXPIRED without minting a session.`

## Troubleshooting
If validation reveals conflicting outcomes, ask the owner which must hold. Mark unresolved scope `BLOCKED`.
