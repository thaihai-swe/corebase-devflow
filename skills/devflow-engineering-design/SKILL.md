---
name: devflow-engineering-design
description: Convert approved work requirements into detailed engineering design without altering requirements silently.
---

# devflow-engineering-design

- **Owns:** `artifacts/work/{work-id-and-name}/technical-design.md` · **Avoid:** Do not implement code, generate a replacement system architecture, or silently accept ambiguous behavior.
- **Entry:** Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-design --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/technical-design.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-engineering-tests.
