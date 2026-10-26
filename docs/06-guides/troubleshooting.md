# Troubleshooting

| Symptom | Likely cause | Safe action |
|---|---|---|
| `Project not initialized` | Missing `.specharness/project.json` | Run `init` in an empty or backed-up project root |
| `CONTEXT_INCOMPLETE` | Missing/stale required source, budget too small | Inspect missing/stale fields, restore source or narrow task |
| Gate `BLOCKED` | Missing tests, unaccepted prerequisite, invalidation, missing review | Read `problems`; do not bypass gate |
| `Illegal transition` | State skipped or wrong progression | Inspect current state and `workflow.NEXT` |
| Evidence `PASS` refused | Externally claimed evidence unverified | Execute actual approved test with `run-check` |
| Install refuses to overwrite | Target file unowned or edited | Back up, review hashes, resolve manually |
| `host-plan` not activated | It is planning-only | Configure actual host manually and conduct a real test |
| Windows failure importing `fcntl` | POSIX-only locking dependency | Use supported POSIX environment or implement/test compatible locking |

Before reporting a bug: record Python version, OS, command and sanitized error output; never paste secrets or arbitrary untrusted files into external issue reports.
