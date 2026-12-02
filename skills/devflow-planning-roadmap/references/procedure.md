# devflow-planning-roadmap — engineering procedure

## Required context and entry

Run `corebase-devflow context get --file docs/product/product-definition.md --outline --format slim`.

## Work method

1. Gather product outcomes, capability groups, non-goals, NFR/security drivers, capacity constraints, and release goals.
2. Group delivery into milestones representing independently demonstrable outcomes—not lists of coding tasks. Preserve existing milestone IDs.
3. Map milestone dependencies (prior capabilities, architectural enablers, external approvals); detect cycles and missing prerequisites.
4. Sequence milestones by dependency, risk retirement, value, and integration order; mark candidate/optional items explicitly.
5. Define entry conditions, owned scope, measurable integration exit criteria, required evidence, and decision gates per milestone.
6. Surface critical path, external blockers, and replanning triggers; label rough estimates as assumptions, never commitments.

## Decision rules and boundaries

- Reconcile existing `docs/delivery/milestone-roadmap.md` without overwriting project-owned content. A roadmap starter does not mandate milestone planning for standalone features; never claim milestone acceptance without evidence.
- Anti-rationalization: never disguise waterfall phases ("Design", "Build", "Test") as outcome milestones or hide unverified dependencies inside an optimistic milestone; surface integration prerequisites early.

## Output and handoff

Populate `templates/roadmap.md` at `docs/delivery/milestone-roadmap.md` (or reconciled equivalent). Return the minimum portable handoff; suggest `devflow-planning-milestone` manually.

## Acceptance checklist

- [ ] Milestones represent measurable outcomes rather than task bundles.
- [ ] Dependency edges have explicit reasons; cycles and missing prerequisites are flagged.
- [ ] Exit criteria require concrete evidence, not elapsed time.
- [ ] Dates/capacities state assumptions and are not presented as commitments; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
