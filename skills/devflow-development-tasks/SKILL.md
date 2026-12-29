---
name: devflow-development-tasks
description: On explicit request, plan ordered implementation tasks.
---

Split accepted work into testable tasks in `artifacts/work/{work-id-and-name}/implementation-tasks.json`.

**Requires:** Accepted criteria, test specification, applicable design and any existing plan.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-development-tasks`.
3. Follow `references/procedure.md`. Use `templates/implementation-tasks.json`.

**Limits:** Do not implement changes, create a roadmap or grant approval.

**Example:** “Plan CSV exports.” Separate basic export from large-file streaming if they need distinct checks.

**Recovery:** If validation finds a cycle, distinguish required outputs from preferred order. Block unresolved cycles.
