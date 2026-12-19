---
name: devflow-product-define
description: Define product scope and normative product-level needs without designing component implementation.
---

# devflow-product-define

- **Owns:** `docs/product/product-definition.md`, `docs/requirements/functional-requirements.md` · **Avoid:** Do not decompose a single feature into implementation tasks or approve product scope on behalf of the user.
- **Entry:** Run `corebase-devflow context get --file docs/product/discovery.md --outline --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/product-requirements.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-architecture-design, devflow-planning-roadmap.
