---
name: devflow-product-init
description: Inspect, validate, and reconcile a DevFlow workspace already scaffolded by install.sh, or advise on adoption of an existing project without overwriting its content.
---

# devflow-product-init

- **Owns:** `docs/project/project-profile.md` · **Avoid:** Do not replace install.sh, overwrite starter files, invent a technology stack or write the PRD.
- **Entry:** Run `corebase-devflow doctor` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/project-profile.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-product-discover, devflow-product-define.
