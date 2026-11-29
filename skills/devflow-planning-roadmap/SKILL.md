---
name: devflow-planning-roadmap
description: Plan delivery into milestone outcomes, dependencies and measurable acceptance gates, not coding tasks.
---

# devflow-planning-roadmap

- **Owns:** `docs/delivery/milestone-roadmap.md` · **Avoid:** Do not require a roadmap for a standalone feature or claim milestone acceptance without evidence.
- **Entry:** Run `corebase-devflow context get --file docs/product/product-definition.md --outline --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/roadmap.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-planning-milestone.
