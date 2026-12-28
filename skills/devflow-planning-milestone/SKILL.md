---
name: devflow-planning-milestone
description: Use when explicitly asked to plan a milestone across work items.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [milestones, integration]
---

# devflow-planning-milestone

## Purpose
Coordinate work IDs and integration gates in `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`.

## Prerequisites
Selected milestone, any formal roadmap and readiness evidence for continuing work.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/index.md --outline`.
3. Follow `references/procedure.md`. Use `templates/milestone-plan.md` as the plan template. Only for separate local allocation, use `templates/milestone-requirements.md` for `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md`.

## Limitations
Do not own work requirements, write implementation tasks or certify completion.

## Examples
“Plan the checkout milestone.” Link payment and order work IDs to one end-to-end checkout gate.

## Troubleshooting
If a work ID is invalid, confirm its canonical path with the owner. Do not renumber or move work.
