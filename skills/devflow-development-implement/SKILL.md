---
name: devflow-development-implement
description: On explicit request, implement an authorized task.
---

Change code and record actual checks.

**Requires:** Explicit task authorization plus a plan or authoritative bounded small-fix decision.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. For a ledger task, include `--task-id TASK_ID` on first entry. Run `corebase-devflow context assemble --work-id ID --skill devflow-development-implement`.
3. Follow `references/procedure.md`. Use `templates/execution-check.json`. Update only execution in `artifacts/work/{work-id-and-name}/implementation-tasks.json` if present.

**Limits:** Never make unrelated edits, invent results, self-verify or invoke verification.

**Example:** “Fix T001’s empty export.” Reproduce it, patch and rerun the test.

**Recovery:** On digest validation failure, inspect `task show` and reconcile changes before retrying.
