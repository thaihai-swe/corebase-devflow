# Optional milestone coordination

A milestone groups standalone work by outcome and dependencies. It is not a prerequisite for a feature, bug fix, or enhancement.

1. Manually invoke `devflow-planning-roadmap` only if a project roadmap is useful.
2. Manually invoke `devflow-planning-milestone` for the selected milestone. Create `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`; create `milestone-requirements.md` only when distinct scoped requirements are needed. Reference canonical `artifacts/{work-id-and-name}/` paths and dependencies without duplicating their requirements or creating engineering placeholders.
3. Select each work item and separately invoke the applicable skills in the [standalone workflow](feature-development.md). Work IDs remain stable and independent of milestone membership. Do not move work folders into milestones.
4. To assess milestone completion, manually invoke `devflow-quality-release` to reconcile required work reports and cross-work integration evidence into `milestone-verification.md` in the milestone folder.
5. Assess a release separately, when requested, in `artifacts/releases/{release-id-and-name}/release-readiness.md`. A release can span milestones or have none.

Every skill invocation requires explicit user selection. Work verification, milestone completion, release readiness, and authorized approval are distinct. Preserve existing root `milestones/` records and IDs unless the owner explicitly approves migration.
