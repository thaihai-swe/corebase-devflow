---
name: devflow-development-tasks
description: Decompose an accepted technical design into dependency-ordered, verifiable engineering tasks.
---

# devflow-development-tasks

- **Owns:** `artifacts/work/{work-id-and-name}/implementation-tasks.json` · **Avoid:** Do not create a second roadmap or implement changes while planning tasks.
- **Entry:** Run `corebase-devflow context assemble --work-id ID --skill devflow-development-tasks --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/implementation-tasks.json`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-development-implement.
