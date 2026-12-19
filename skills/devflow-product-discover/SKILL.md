---
name: devflow-product-discover
description: Reconcile the project profile or research product problems and repository behavior for discovery.
---

# devflow-product-discover

- **Owns:** `docs/project/project-profile.md`, `docs/product/discovery.md` · **Avoid:** Do not replace install.sh, overwrite custom starters, invent a stack, modify application code, approve product strategy, or manufacture stakeholder research.
- **Entry:** Run `corebase-devflow doctor` (and `corebase-devflow context get --file docs/project/project-profile.md --outline --format slim` when present; machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/project-profile.md` and/or `templates/discovery-report.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-product-define, devflow-engineering-specify.
