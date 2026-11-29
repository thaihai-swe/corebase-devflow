---
name: devflow-product-discover
description: Research product problems or existing repository behavior and surface evidence, constraints, unknowns and risks.
---

# devflow-product-discover

- **Owns:** `docs/product/discovery.md` · **Avoid:** Do not approve product strategy, change implementation, or manufacture stakeholder research.
- **Entry:** Run `corebase-devflow context get --file docs/project/project-profile.md --outline --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/discovery-report.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-product-define, devflow-engineering-specify.
