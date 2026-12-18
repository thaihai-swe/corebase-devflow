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

```bash
corebase-devflow workflow route --intent fix --inspect src/orders.py --inspect src/client.js
```

Use 1–8 known project text files (64 KiB each). The command reports digests, selected Python and JS/TS one-hop imports, root markers, and up to 24 tracked names matching source stems. `null` means the bounded Git listing was unavailable; an empty list is not proof of no consumers. No project tests or builds run.

`declared_risks` records explicit flags; `risk_flags` also includes intent defaults and keyword hints. A comment can produce a false alarm. Review callers and consumer tests, read relevant decisions and conventions, and check project commands against CI. Expand with `context get --file PATH --symbol NAME --with-imports --format slim` for unresolved dependencies. Do not treat candidates as authoritative, complete, or permission to omit a stage. Inspection offers no omission shortcuts.
