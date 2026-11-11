# devflow-planning-milestone — quality checklist

## Stage-specific acceptance

- [ ] Selected milestone and canonical requirement sources identified with revisions; readiness gaps reported.
- [ ] Milestone requirement allocations, milestone plan and feature records use stable, unique IDs and resolvable paths.
- [ ] Every feature has bounded independent acceptance, assigned milestone, dependencies and declared type (`feature`, `enabler`, `defect`, `verification`).
- [ ] Exactly one canonical `feature.md` exists for each allocated feature, under `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/`.
- [ ] Feature `## Behavioral specification` remains NOT_STARTED until the specify skill is explicitly invoked.
- [ ] All feature paths are linked from `milestone-plan.md`, with cross-feature integration gates documented.
- [ ] No duplicate feature plans, implementation tasks or verification evidence fabricated during planning.
- [ ] Existing approved documents and any legacy step/artifact records preserved without implicit migration.
- [ ] Review, evidence and approval status are not invented. Only next manual skill suggested.
