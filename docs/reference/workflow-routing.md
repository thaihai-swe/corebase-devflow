# Workflow routing

For new work, `workflow route --intent fix --signal localized --risk authorization` suggests one manual entry point. Inspect the source evidence before deciding which activities apply. For existing work, [resume](../guides/session-management.md) instead of starting over.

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
