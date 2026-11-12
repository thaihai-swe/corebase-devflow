# Standalone feature development

For new bounded work, manually invoke `devflow-engineering-specify` to create `artifacts/{work-id-and-name}/requirements.md`. Use `FEAT-001`, `BUG-001`, or `EN-001` as independent examples; preserve established IDs. Read an existing applicable project SRS, but do not require a new SRS, planner, roadmap, or milestone before standalone specification.

Reference sequence, with **a separate explicit user invocation for every skill**:

`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.

Use the shortest safe risk-based flow. Reuse valid existing inputs and explain inapplicable stages. Create applicable records alongside requirements as work occurs; do not scaffold placeholder stages. Code and tests stay in their established repository locations. Never present NOT_RUN checks as PASS or infer approval from stage completion.

A milestone is optional coordination that references this work path. It does not own or move the folder. Release assessment is separate and optional. See [milestone workflow](milestone-development.md) and [workflow overview](workflow-overview.md).
