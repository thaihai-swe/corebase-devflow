# Factory execution boundary

**Current contract:** [DF-CON-04 and DF-SEC-01](product-and-requirements.md) require manual selection of every skill and no unsafe automatic execution. [Factory operations](../guides/factory-operations.md) report observations, draft improvements and propose activities. These read-only operations are not a scheduler, an approval record or a way to resume side effects. The existing task CLI retains its separate authorization checks.

See the [four coordination models](../guides/governed-factory.md#four-ways-to-coordinate-work) for a worked example of how supervised and delegated work would differ from today’s assisted planning.

## Decision required: supervised execution (phase 4)

**Proposed, not enabled.** Keep the manual behavior as the default. A supervised activity would change the explicit invocation contract for hosts, teams, installers, skill procedures and tools consuming `next_skill_auto_invoked`. A repository flag, typed actor name, Markdown approval, or agent-generated JSON cannot establish this authority.

The lower-risk option is to retain manual selection and use the plan only as a checklist. To permit a bounded exception, review the specific requirement change, supported host and enforcement mechanism through the project's approval process before implementing automatic dispatch. The exception would need all of these properties:

- An external trusted host verifies the approver and enforces the reviewed project, workspace, activity list, write paths, source and plan revisions, expiry, revocation, tool/network permissions, time and attempt limits. Unknown capabilities deny execution.
- Recheck immediately before each activity. Scope drift, ambiguous inputs, evidence changes, expired grants or unavailable controls stop the run. An activity cannot expand its own grant or approve its own result.
- Record before/after revisions and outcomes. After interruption, reconcile actual changes with the last confirmed checkpoint; an unknown result is not a retry. Stop before independent acceptance, policy changes or deployment.
- Exercise denied writes, revoked grants, cancellation, timeout after a write and stale evidence in a disposable host. Verify the actual host denial, not only a runtime message. Disabling supervision must prevent new starts, preserve existing changes and permit explicit manual recovery.

## Decision required: parallel workers (phase 5)

**Proposed, not enabled.** Depend on demonstrated supervised recovery and a separately reviewed isolation provider. `task parallel-ready` reports overlap in declared targets, not conflicts in shared services, schema changes, generators or global state. Serial execution remains the fallback when independence cannot be established.

A host would need to isolate workers from a common pinned revision, reserve bounded targets and resources, reject overlapping or undeclared writes and cancel outstanding work on invalidation. Reconcile partial failures before merging. Test the integrated revision independently; worker results never transfer automatically. Compare rework, defects and review time against a matched serial pilot before expanding concurrency. On rollback, stop dispatch, preserve each diff and its evidence, and resume manually from reviewed state. Never reset a contributor's working tree.
