---
name: devflow-planning-milestone
description: Group independent work IDs into milestones with integration gates.
---

# devflow-planning-milestone

- **Owns:** `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`, `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md` · **Avoid:** Do not create or own work requirements, write implementation tasks or certify milestone completion.
- **Entry:** Run `corebase-devflow context get --file docs/index.md --outline` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/milestone-plan.md`, `templates/milestone-requirements.md`. Validate against `## Acceptance checklist`.
