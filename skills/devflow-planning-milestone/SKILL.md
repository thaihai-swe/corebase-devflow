---
name: devflow-planning-milestone
description: On explicit request, plan a milestone across work items.
---

Coordinate work IDs and integration gates in `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`.

**Requires:** Selected milestone, any formal roadmap and readiness evidence for continuing work.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/index.md --outline`.
3. Follow `references/procedure.md`. Use `templates/milestone-plan.md`. Only for separate local allocation, use `templates/milestone-requirements.md` for `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md`.

**Limits:** Do not own work requirements, write implementation tasks or certify completion.

**Example:** “Plan the checkout milestone.” Link payment and order work IDs to one end-to-end checkout gate.

**Recovery:** If a work ID is invalid, confirm its canonical path with the owner. Do not renumber or move work.
