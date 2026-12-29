---
name: devflow-product-define
description: On explicit request, define product scope and requirements.
---

Define user needs, goals and exclusions in `docs/product/product-definition.md`.

**Requires:** Explicit product intent, any discovery findings and existing requirements for revisions.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/index.md --outline`.
3. Follow `references/procedure.md`. Use `templates/product-requirements.md`. For an explicitly requested, applicable project baseline, reconcile `docs/requirements/functional-requirements.md` and preserve requirement IDs.

**Limits:** Do not create implementation tasks or approve scope on behalf of the user.

**Example:** “Define the first offline reading release.” Describe who needs saved articles and which sync behaviors are out of scope.

**Recovery:** If evidence conflicts with stated intent, validate the discrepancy with the product owner before changing scope.
