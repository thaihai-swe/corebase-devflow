---
name: devflow-product-define
description: Use when explicitly asked to define product scope and requirements.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [product, requirements]
---

# devflow-product-define

## Purpose
Define user needs, goals and exclusions in `docs/product/product-definition.md`.

## Prerequisites
Explicit product intent, any discovery findings and existing requirements for revisions.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/index.md --outline`.
3. Follow `references/procedure.md`. Use `templates/product-requirements.md` as the product template. For an explicitly requested, applicable project baseline, reconcile `docs/requirements/functional-requirements.md` and preserve requirement IDs.

## Limitations
Do not create implementation tasks or approve scope on behalf of the user.

## Examples
“Define the first offline reading release.” Describe who needs saved articles and which sync behaviors are out of scope.

## Troubleshooting
If evidence conflicts with stated intent, validate the discrepancy with the product owner before changing scope.
