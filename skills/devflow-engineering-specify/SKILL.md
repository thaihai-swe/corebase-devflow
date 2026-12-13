---
name: devflow-engineering-specify
description: Create or update implementation-ready work requirements from an explicit objective; sole owner of work scope, FR/NFR and acceptance criteria.
---

# devflow-engineering-specify

- **Owns:** `artifacts/work/{work-id-and-name}/requirements.md` · **Avoid:** Do not prescribe implementation details or invent a missing product approval.
- **Entry:** Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-specify --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/requirements.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-engineering-design, devflow-engineering-tests.
