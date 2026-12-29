---
name: devflow-engineering-specify
description: On explicit request, define work scope and acceptance criteria.
---

Specify behavior and constraints in `artifacts/work/{work-id-and-name}/requirements.md`.

**Requires:** Explicit objective, applicable governing requirements and current behavior for changes.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. For new work, initialize once as described in `references/procedure.md`. Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-specify`.
3. Follow `references/procedure.md`. Use `templates/requirements.md`.

**Limits:** No implementation prescriptions or inferred approvals.

**Example:** Replace “Auth works” with `AC-001: POST /tokens with an expired refresh token returns HTTP 401 and error code TOKEN_EXPIRED without minting a session.`

**Recovery:** If validation reveals conflicting outcomes, ask the owner which must hold. Mark unresolved scope `BLOCKED`.
