# Harness Configuration (`.corebase-devflow/config/`)

<!-- devflow:starter -->

This directory is **project-owned**. `install.sh --upgrade` and `--uninstall` never overwrite files here (optional `quality-gates.json`).

By contrast, sibling directories inside `.corebase-devflow/` (`bin/`, `devflow_runtime/`, `shared/`, `VERSION`, `manifest.json`) are **kit-managed** and checksum-verified—do not hand-edit them. Disposable caches (`cache/`, `local.json`, `telemetry.jsonl`) are gitignored via `.corebase-devflow/.gitignore`.

## Safe configuration

Review shared settings before committing them. Reference the approved secret store rather than embedding credentials. Keep machine-local overrides private. Check configuration changes against the installed runtime; a setting is not evidence that a check ran.
