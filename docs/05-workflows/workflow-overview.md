# CoreBase DevFlow — Three Primary Development Workflows

CoreBase DevFlow is an AI Software Engineering Harness. The **milestone feature** is the unified delivery work unit. Application code and actual tests remain in existing project directories. **Every `devflow-*` skill requires a separate explicit user invocation**, and no next stage is automatic.

## 1. Feature-first development (minimal milestone)

Use this when delivering a small feature without a previously formalized roadmap. Create or reuse a minimal real milestone (for example `M0-ad-hoc`), then use `devflow-planning-milestone` to create one `M0-F01-*` feature record with bounded scope and acceptance expectations. Full product-definition and roadmap documents are only required when project scope makes them mandatory; do not invent them.

The planner owns `milestones/M0-ad-hoc/milestone-plan.md` and the planning allocation of `milestones/M0-ad-hoc/features/M0-F01-example/feature.md`. Manually invoke `devflow-engineering-specify` to complete that **same** `feature.md`. Next use the manually invoked design → tests → tasks → implementation → verification stages as applicable. Each produces its record in the **same feature folder**. Do not generate `artifacts/FEAT-*` for new work.

## 2. Milestone-driven development (roadmap delivery)

1. `devflow-product-define` resolves product scope, optionally followed by `devflow-architecture-design`.
2. `devflow-planning-roadmap` establishes milestone order and integration outcomes.
3. `devflow-planning-milestone` allocates requirements, creates a milestone plan and one canonical `feature.md` for each bounded `M*-F*` milestone deliverable.
4. For each feature, manually invoke `devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`. Never infer that one skill authorizes the next.
5. `devflow-quality-release` aggregates all feature reports and **cross-feature integration evidence** into `milestones/{milestone}/milestone-verification.md`. A verified feature is not automatically a completed milestone or an approved release.

Non-product deliverables still use a milestone feature ID and the same structure, with `type: enabler`, `defect`, or `verification` and a reason. There is no `development-steps/` delivery layer in vNext.

## 3. Existing-codebase changes (brownfield)

Start by resolving existing repository conventions and requirements using `devflow-product-discover` where useful. Select an existing milestone feature or create a minimal maintenance milestone feature through `devflow-planning-milestone`. With the selected canonical `feature.md`, specify the behavior delta and regression criteria without rewriting upstream scope. Then use scoped engineering design, test planning, tasks, implementation, and verification as necessary. Preserve existing approved sources, paths, and any legacy step/artifact directories until explicitly authorized migration.

## Reference skill sequence and primary outputs

| Skill | Primary output |
|---|---|
| devflow-product-init | `docs/00-project/project-profile.md` |
| devflow-product-discover | `docs/01-product/discovery.md` |
| devflow-product-define | `docs/01-product/product-definition.md` |
| devflow-architecture-design | `docs/03-architecture/architecture-overview.md` |
| devflow-architecture-decision | `docs/03-architecture/decisions/{work_id}.md` |
| devflow-planning-roadmap | `docs/05-delivery/milestone-roadmap.md` |
| devflow-planning-milestone | Milestone requirements + `milestone-plan.md` + each feature's **same** `feature.md` |
| devflow-engineering-specify | Updates selected feature's **existing** `feature.md` behavioral sections |
| devflow-engineering-design | `{feature-root}/technical-design.md` |
| devflow-engineering-tests | `{feature-root}/test-specification.md` |
| devflow-development-tasks | `{feature-root}/implementation-tasks.md` |
| devflow-development-implement | Actual code/tests and `{feature-root}/implementation-record.md` |
| devflow-quality-verify | `{feature-root}/verification-report.md` |
| devflow-quality-release | `milestones/{milestone}/milestone-verification.md` |
| devflow-system-knowledge | `docs/00-project/memory/{work_id}.md` when applicable |
| devflow-system-maintain | `docs/00-project/maintenance/{work_id}/skill-diagnostics.md` |

`{feature-root}` = `milestones/{milestone-id-and-name}/features/{feature-id-and-name}`. The next stage is always a **suggestion**, not authorization; source status, actual test execution, review decisions, and handoff evidence must be recorded separately.
