# Reliable execution

Treat the task record, not the conversation, as the starting point. Check the current scope, approved plan, task dependencies, target files and permission to edit. A pending task with satisfied prerequisites may still share a write target with another task.

For example, refund recording and stock restoration may appear independent. If both change the cancellation transaction, serialize the edits or agree on distinct ownership first. Run an integration test against the combined result even when both isolated tests pass.

Use `workflow status --work-id FEAT-001 --format slim` with the actual ID to inspect eligibility. Its totals cover mapped criteria only. Compare them with the original requirements for omissions. Record the changed revision, command, result and unresolved checks before handing off. If interrupted, [recover the session](session-management.md) before retrying.

## Check eligibility

```text
Dependencies ready? → targets distinct? → authority current?
       no ↓                 no ↓                no ↓
       wait              coordinate          ask owner
```

[Related diagrams and sources](../visualizations/README.md#06-artifacts-and-traceability)

## Engineering status

Ask: “Show engineering status for FEAT-001. Which criteria lack fresh verification, and what should I review first?” From the installed project root:

```bash
./.corebase-devflow/bin/corebase-devflow workflow status --work-id FEAT-001 --engineering --format slim
```

Read the specification counts first. Then compare planned tests with fresh passes. If one of two criteria has a passing task and the other has no task, ledger coverage can show **1/1** while the engineering view shows **passed=1, unmapped=1**. A missing task is not a failed test. Inspect the scope before creating more work.

Omit `--format slim` for the full map and findings. Project knowledge covers the repository, not just this feature. Add `--release R1-books` only for an applicable release folder. Absent release input means **not evaluated**. This view runs no tests and grants no approval. See [status semantics](../reference/cli-and-api.md#engineering-status).
