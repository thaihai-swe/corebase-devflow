---
name: devflow-architecture-design
description: Design system boundaries, interfaces and tradeoffs under nonfunctional constraints.
---

# devflow-architecture-design

- **Owns:** `docs/architecture/overview.md` · **Avoid:** Do not generate a feature implementation plan or record an unapproved ADR as binding.
- **Entry:** Run `corebase-devflow context get --file docs/requirements/index.md --outline --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/system-architecture.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-architecture-decision, devflow-planning-roadmap, devflow-engineering-design.
