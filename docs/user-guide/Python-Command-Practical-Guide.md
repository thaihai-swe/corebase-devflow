# CoreBase DevFlow — CLI Practical Guide

All local utilities run on **plain Python 3.9+ standard library** (zero third-party installs) through the project-local launcher:

- **POSIX (macOS/Linux):** `./.corebase-devflow/bin/corebase-devflow`
- **Windows:** `.\.corebase-devflow\bin\corebase-devflow.cmd`
- **Optional shell shortcut:** `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"`

All commands emit compact JSON by default (pass `--human` for indented JSON) and follow uniform exit codes: `0` = OK / structurally checked, `1` = error (`DF_ERR_*` + `remediation`), `2` = CLI usage error, `3` = review required / partial / blocked / stale.

## 1. Diagnostics & lifecycle (`doctor`, `lifecycle`)

```bash
corebase-devflow doctor
corebase-devflow doctor --fix-safe
corebase-devflow lifecycle --file docs/product/product-definition.md
```

- `doctor` verifies `.corebase-devflow/manifest.json` SHA-256 hashes, `.corebase-devflow/VERSION`, and starter statuses.
- `doctor --fix-safe` restores a missing `.corebase-devflow/.gitignore` and removes corrupt disposable JSON files under `.corebase-devflow/cache/`.

## 2. Workflow helpers (`workflow`)

```bash
corebase-devflow workflow suggest --goal "add OAuth token refresh" --human
corebase-devflow workflow status --human
corebase-devflow workflow route --profile standard --risk security --human
corebase-devflow workflow init-work --type FEAT --slug session-timeout
corebase-devflow workflow set-omission --work-id FEAT-001 --stage technical-design.md --reason "Localized fix" --source-ref src/session.py
corebase-devflow workflow set-delta --work-id FEAT-001 --delta-file /tmp/srs-delta.json
corebase-devflow workflow delta-preview --work-id FEAT-001 --human
corebase-devflow workflow next --work-id FEAT-001 --human
corebase-devflow workflow close-check --work-id FEAT-001 --human
corebase-devflow workflow archive-check --work-id FEAT-001 --human
```

## 3. Bounded context retrieval (`context`)

`context` provides exactly four verbs: `get`, `assemble`, `handoff`, and `metrics`. Add `--format slim` (and optionally `--short-hash`) to minimize transport bytes.

```bash
# Outlines, headings, symbols with local imports, multi-file sections, policies, git diffs
corebase-devflow context get --file src/session.py --outline --format slim
corebase-devflow context get --file src/session.py --symbol validate_token --with-imports --format slim
corebase-devflow context get --section artifacts/FEAT-001-session-timeout/requirements.md#Behavioral\ specification --format slim
corebase-devflow context get --policy core-protocol.md --heading "4. Progressive context & stop rule" --format slim
corebase-devflow context get --git-diff HEAD --format slim

# Task & evidence projections
corebase-devflow context get --work-id FEAT-001 --task-id T001 --format slim
corebase-devflow context get --work-id FEAT-001 --task-id T001 --evidence --failed-only --format slim

# Priority-ordered contract assembly
corebase-devflow context assemble --work-id FEAT-001 --skill devflow-engineering-design --format slim

# Handoff creation, validation, compact summary, embedding, and resume check
corebase-devflow context handoff --create --validate --work-id FEAT-001 --skill devflow-engineering-specify
corebase-devflow context handoff --compact-summary --work-id FEAT-001 --prompt
corebase-devflow context handoff --resume --record .corebase-devflow/cache/handoffs/FEAT-001/devflow-engineering-specify.json
corebase-devflow context handoff --embed artifacts/FEAT-001-session-timeout/requirements.md --work-id FEAT-001 --record /tmp/context.json

# Excerpt & host telemetry metrics
corebase-devflow context metrics --selection /tmp/selection.json
```

## 4. Canonical task lifecycle (`task`)

Structured work uses `artifacts/{work-id-and-name}/implementation-tasks.json` (schema version `"2"`). Every mutating command requires `--expected DIGEST` returned by `show`, `list`, or `validate`.

```bash
corebase-devflow task validate --work-id FEAT-001
corebase-devflow task list --work-id FEAT-001 --human
corebase-devflow task next --work-id FEAT-001 --human
corebase-devflow task graph --work-id FEAT-001 --format ascii
corebase-devflow task show T001 --work-id FEAT-001 --with-deps --human

# Human plan approval & auditable authorization receipt
corebase-devflow task approve --work-id FEAT-001 --actor "Jane Doe" --note "Reviewed scope and tests" --expected DIGEST
corebase-devflow task authorize --work-id FEAT-001 --skill devflow-development-implement --actor "Jane Doe" --note "Authorized T001"

# Authorized implementation execution
corebase-devflow task start T001 --work-id FEAT-001 --expected DIGEST --authorization artifacts/FEAT-001-session-timeout/evidence/impl-auth.json
corebase-devflow task check T001 --work-id FEAT-001 --expected DIGEST --authorization artifacts/FEAT-001-session-timeout/evidence/impl-auth.json --run -- python3 -m unittest
corebase-devflow task progress T001 --work-id FEAT-001 --changed-file src/session.py --expected DIGEST --authorization artifacts/FEAT-001-session-timeout/evidence/impl-auth.json
corebase-devflow task finish T001 --work-id FEAT-001 --revision REV --expected DIGEST --authorization artifacts/FEAT-001-session-timeout/evidence/impl-auth.json
corebase-devflow task block T001 --work-id FEAT-001 --reason "Blocked on upstream schema decision" --expected DIGEST --authorization artifacts/FEAT-001-session-timeout/evidence/impl-auth.json

# Independent verification (write verification-report.md first)
corebase-devflow task verify T001 --work-id FEAT-001 --from-report --evidence evidence/RUN-001.log --expected DIGEST --authorization artifacts/FEAT-001-session-timeout/evidence/verify-auth.json
corebase-devflow task refresh --work-id FEAT-001 --expected DIGEST --authorization artifacts/FEAT-001-session-timeout/evidence/verify-auth.json
```

## 5. Unified check, impact, quality gates & providers

```bash
corebase-devflow check --work-id FEAT-001 --human
corebase-devflow check --work-id FEAT-001 --strict --impact --delta
corebase-devflow impact analyze --work-id FEAT-001 --changed-file src/session.py --base-revision HEAD
corebase-devflow quality init --stack python
corebase-devflow quality validate
corebase-devflow quality evaluate --work-id FEAT-001 --task-id T001
corebase-devflow providers list --root .
```

## 6. Maintainer commands (source kit only)

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 -m unittest discover -s tests -v
python3 tools/assess_quality.py --benchmark-transport --repeats 5
python3 tools/assess_quality.py --benchmark-feature --host codex
python3 tools/assess_quality.py --benchmark-feature --host claude
python3 tools/evaluate_pilot.py --dry-run
```
