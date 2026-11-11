# Feature development

For a bounded milestone feature identified by `M*-F*`, all work begins at `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md`. The milestone planner creates its identity and initial scope. The specify skill writes only behavioral specification sections of **the same** feature.md. Design, tests, tasks, implementation and verification records live alongside it, and application code remains in its established repository location.

Recommended **manual-only** stage sequence:

`devflow-planning-milestone` → `devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify` → `devflow-quality-release` (milestone closure).

Skip an inapplicable artifact only with a reason; never present NOT_RUN checks as PASS or assume acceptance from a stage completion. See [milestone workflow](milestone-development.md).
