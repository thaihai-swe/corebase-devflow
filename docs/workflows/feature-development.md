# Standalone feature development

For new bounded work, manually invoke `devflow-engineering-specify` to create `artifacts/{work-id-and-name}/requirements.md`. Use `FEAT-001`, `BUG-001`, or `EN-001` as independent examples; preserve established IDs. Read an existing applicable project SRS, but do not require a new SRS, planner, roadmap, or milestone before standalone specification.

Reference sequence, with **a separate explicit user invocation for every skill**:

`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.

Use the shortest safe risk-based flow. Reuse valid existing inputs and explain inapplicable stages. Create applicable records alongside requirements as work occurs; do not scaffold placeholder stages. Code and tests stay in their established repository locations. Never present NOT_RUN checks as PASS or infer approval from stage completion.

A milestone is optional coordination that references this work path. It does not own or move the folder. Release assessment is separate and optional. See [milestone workflow](milestone-development.md) and [workflow overview](workflow-overview.md).

### Offline contract regression boundary

The kit includes `runtime/test_context_workflow.py` to check each recommended handoff in the six-skill sequence, verify that none auto-invokes the next skill, and exercise traceability and evidence-negative paths on isolated sample artifacts. Run it with `python3 runtime/test_context_workflow.py` from the kit root. These checks establish **contract and validator behavior**, not a completed AI coding workflow. Actual coding, test execution, code review, and approval require a separately authorized host-backed pilot with recorded source revision and reproducible evidence; see [live pilot evaluation](../user-guide/live-pilot-evaluation.md).

## Workflow selection and consistency review

Use `workflow route --profile standard` to view the normal skill path; explicitly choose each skill. Review actual diff, security constraints and unrelated changes. Use `workflow converge` for structural inconsistencies and the independent quality skill for semantic correctness and actual execution evidence.
