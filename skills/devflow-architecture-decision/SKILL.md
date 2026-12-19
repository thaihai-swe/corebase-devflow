---
name: devflow-architecture-decision
description: Record or revisit architecture decisions, alternatives and consequences.
---

# devflow-architecture-decision

- **Owns:** `docs/architecture/decisions/{work_id}.md` · **Avoid:** Do not silently rewrite accepted ADR history or treat a recommendation as authorized approval.
- **Entry:** Run `corebase-devflow context get --file docs/architecture/overview.md --outline --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/architecture-decision.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-architecture-design, devflow-engineering-design.
