---
name: devflow-planning-roadmap
description: On explicit request, sequence product outcomes into milestones.
---

Plan dependencies and acceptance gates in `docs/delivery/roadmap.md`.

**Requires:** Canonical product scope plus any delivery constraints and architecture dependencies.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/product/product-definition.md --outline`.
3. Follow `references/procedure.md`. Use `templates/roadmap.md` for milestone scope, sequencing and exit evidence.

**Limits:** Standalone features need no roadmap. Do not claim acceptance without evidence.

**Example:** “Sequence the offline editing rollout.” Identify what must be proven about local saves before adding sync.

**Recovery:** If a deadline conflicts with a dependency, validate both with their owners and flag the blocked outcome.
