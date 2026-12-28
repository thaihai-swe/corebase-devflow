# Workflow routing

For new work, `workflow route --intent fix --signal localized --risk authorization` suggests one manual entry point. Inspect the source evidence before deciding which activities apply. For existing work, use `workflow route --work-id FEAT-001`. The ID selects one workspace; missing work is an error, not a new request. Current readiness and recovery take precedence over an intent's default entry point. Declared risks still add safeguards.

`workflow status --format slim` shows each item's continuation status, task and recovery findings without proposing another skill. `workflow resume --work-id FEAT-001 --format slim` adds Git and recorded check details. Use [session recovery](../guides/session-management.md) before retrying anything. `workflow next` gives the underlying readiness advice. None of these commands authorizes execution.

Use `workflow route --format slim` for a short manual recommendation with safeguards. The last consideration advises Quick for new localized fixes/refactors without other signals or risks, Assured for risks, broad scope or ambiguity, and Standard otherwise. Confirm actual scope and risk first. These are suggestions, not stored profiles, approvals or permission to omit work. Existing work still follows readiness and recovery.

Use [assisted planning](../guides/factory-operations.md#plan-without-starting-work) to see possible activities and ledger dependencies together. `route` JSON identifies the advice profile as `quick`, `standard` or `assured`; `plan` uses `existing` for a current work item.

For automation, check `continuation_status` on each status item, not just the dashboard's top-level status. A route's `first_skill` is null for human decisions or when no skill is appropriate. Read `reason`, `blockers` and `recovery` before considering a suggested command. `starting_prompt` is a fresh-session request, not an instruction to start a task.

Repeat `--risk` as needed. Safeguards accumulate, including when the cause is unknown. Material risks require independent review and owner authorization.

| Risk | Check |
|---|---|
| `security` | Threats and security controls |
| `sensitive-data` | Access, retention and disclosure |
| `migration` | Compatibility and rollback |
| `public-interface` | Consumer compatibility |
| `production` | Monitoring and recovery |
| `billing` | Transaction integrity, retries and idempotency |
| `authorization` | Allowed and denied access |

See [intent inputs](../guides/adaptive-work.md#start-with-intent) and the [router source](../../runtime/devflow_runtime/workflow/router.py).

## Inspect relevant sources

Skip routing when you know which skill to use. Use `workflow inventory` for project markers and `context get --file PATH --symbol NAME --with-imports --format slim` for a source and its local imports. Trace callers, tests and decisions before judging impact. Names and keywords do not determine risk. Justify any omission from current evidence, never from a route.
