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
