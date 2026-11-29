---
name: devflow-engineering-tests
description: Specify repeatable tests and test data for requirements before or during coding.
---

# devflow-engineering-tests

- **Owns:** `artifacts/work/{work-id-and-name}/test-specification.md` · **Avoid:** Do not claim tests executed or mark a planned scenario as passing.
- **Entry:** Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-tests --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/test-specification.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-development-tasks.
