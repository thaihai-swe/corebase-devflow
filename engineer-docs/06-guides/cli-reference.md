# CLI reference — implemented entrypoints

Command format: `python -m specharness <action> [--root PROJECT] [other flags]`.

The following actions are parsed by `specharness/__main__.py`:

- `init`
- `source`
- `task`
- `context`
- `evidence`
- `gate`
- `accept`
- `demo`
- `link`
- `invalidate`
- `acknowledge`
- `run-check`
- `skills`
- `compile`
- `transition`
- `remember`
- `recall`
- `benchmark`
- `approve`
- `audit`
- `delta`
- `migration-scan`
- `host-plan`
- `require-reviews`

## Examples

```bash
python -m specharness init --root /tmp/new-harness-project
python -m specharness task --root /tmp/new-harness-project --id M04-S01 --scope step --check unit
python -m specharness source --root /tmp/new-harness-project --path docs/requirements.md --trust authoritative_project --required-for M04-S01
python -m specharness compile --root /tmp/new-harness-project --task M04-S01 --skill devflow-engineering-specify
python -m specharness gate --root /tmp/new-harness-project --id M04-S01
python -m specharness audit --root /tmp/new-harness-project
python -m specharness host-plan --root /tmp/new-harness-project --host codex
```

The `source` example requires you to create `docs/requirements.md` in the target project first. `run-check` accepts an executable argv after `--` and executes it with current-user privileges. The CLI reports `ERROR` for contract exceptions and nonzero exit codes for blocked/incomplete statuses where implemented. Consult `python -m specharness <action> --help` for exact switches. The list above describes parser actions, not a security-vetted stable API.
