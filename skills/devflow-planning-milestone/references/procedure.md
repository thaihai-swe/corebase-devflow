# devflow-planning-milestone — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-planning-milestone`. Read `references/contract.json`, resolve the selected milestone, roadmap, canonical requirements and actual prerequisite evidence. Missing or conflicting required sources block unsupported claims. Reconcile existing milestones and feature IDs, including legacy step records; do not silently migrate files or transfer approval.

## Work method

1. Identify the milestone's measurable outcome, parent `REQ-*` references, allocated `MR-*` identifiers, dependencies and integration gates.
2. Divide the outcome into **milestone-sized, independently verifiable features** with stable `M*-F*` IDs; one accountable milestone per feature. Assign type `feature`, `enabler`, `defect` or `verification` and give a rationale for non-feature types.
3. Record feature-level scope, exclusions, prerequisites, requirement IDs, interfaces and expected acceptance evidence without inventing implementation-ready behavioral scenarios.
4. Create or reconcile `docs/02-requirements/milestone-requirements/{milestone-id-and-name}.md` using `templates/milestone-requirements.md`. Keep requirement texts authoritative in the SRS.
5. Create or reconcile `milestones/{milestone-id-and-name}/milestone-plan.md` using `templates/milestone-plan.md`, including feature dependency order and milestone integration checks.
6. Create **one canonical** `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md` per feature using `templates/feature.md`. Own `## Feature identity and planning allocation` and the planning identity metadata; leave `## Behavioral specification` clearly NOT_STARTED for the engineering-specify owner. Do not create extra engineering artifacts, implementation tasks or duplicate specifications.
7. Validate unique IDs, document and ownership links, cross-feature gates, and prerequisite state. Provide a handoff to explicitly invoke `devflow-engineering-specify` for a chosen feature.

## Decision rules and boundaries

- A feature is a bounded milestone deliverable, not an implementation task. Do not turn every coding activity into a feature; coding tasks belong in `implementation-tasks.md` later. Non-feature deliverables use the same feature directory with a declared type.
- Preserve `development-steps/` and `artifacts/` **only as untouched legacy inputs** when present. Map old steps to new features explicitly with owner approval; multiple steps may correspond to one new feature.
- Do not fill behavioral specification sections, run tests, close a milestone, or invoke the next skill automatically.
- Require source provenance, accurate status, no inferred approvals and no fabricated verification.

## Output and handoff

Apply `templates/milestone-requirements.md`, `templates/milestone-plan.md` and `templates/feature.md`. Confirm all three contract output types are present when applicable. Report changed paths, feature IDs/types, actual checks, unresolved dependencies and the next **manually invoked** engineering-specify skill. No implicit migration or auto-chaining.
