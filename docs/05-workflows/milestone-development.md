# Milestone development — unified feature workflow

1. Manually invoke `devflow-planning-roadmap` to establish milestone outcomes in `docs/05-delivery/milestone-roadmap.md`.
2. Manually invoke `devflow-planning-milestone` for the selected milestone. It creates or reconciles milestone requirements, `milestones/{milestone}/milestone-plan.md` and one planned `features/{feature}/feature.md` per bounded deliverable. Its behavioral sections remain NOT_STARTED.
3. Select one feature and manually invoke `devflow-engineering-specify`. It fills **the existing** feature.md's behavioral specification and AC IDs without changing planning-owned scope.
4. Manually invoke `devflow-engineering-design`, `devflow-engineering-tests`, `devflow-development-tasks`, `devflow-development-implement`, then `devflow-quality-verify` as the authorized prerequisites become available. Every engineering record stays within the same feature directory.
5. Once all required features are verified, manually invoke `devflow-quality-release` to aggregate feature verification, cross-feature/integration gates and release readiness into `milestones/{milestone}/milestone-verification.md`. A feature's PASS is not a milestone release approval.

Each skill invocation remains separate. Do not infer acceptance or run the next skill automatically. For non-feature infrastructure work, use the same feature ID convention with `type: enabler`, `defect` or `verification`.
