---
name: devflow-development-implement
description: Implement approved work and collect actual test evidence using the host tools available.
---

# devflow-development-implement

- **Owns:** `artifacts/work/{work-id-and-name}/implementation-tasks.json` · **Avoid:** Do not perform unrelated refactors, invent test results or auto-invoke verification.
- **Entry:** Include `--task-id` for a selected ledger task on the first call. Run `corebase-devflow context assemble --work-id ID --skill devflow-development-implement --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/execution-check.json`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-quality-verify.
