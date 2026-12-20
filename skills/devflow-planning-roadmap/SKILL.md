---
name: devflow-planning-roadmap
description: Plan roadmap outcomes, dependencies and milestone acceptance gates.
---

# devflow-planning-roadmap

- **Owns:** `docs/delivery/roadmap.md` · **Avoid:** Do not require a roadmap for a standalone feature or claim milestone acceptance without evidence.
- **Entry:** Run `corebase-devflow context get --file docs/product/product-definition.md --outline` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/roadmap.md`. Validate against `## Acceptance checklist`.
