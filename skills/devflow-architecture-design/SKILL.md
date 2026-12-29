---
name: devflow-architecture-design
description: On explicit request, design system boundaries and interfaces.
---

Map components, data flows and tradeoffs in `docs/architecture/overview.md`.

**Requires:** Canonical requirements, applicable nonfunctional constraints and any existing architecture.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/requirements/index.md --outline`.
3. Follow `references/procedure.md`. Use `templates/system-architecture.md` for boundaries, dependencies and failure paths.

**Limits:** Do not plan feature implementation or treat unapproved decisions as binding.

**Example:** “Design the order processing boundary.” Show who owns order state and what happens when payment times out.

**Recovery:** If a requirement conflicts with an accepted ADR, validate both revisions and surface the conflict to the owner.
