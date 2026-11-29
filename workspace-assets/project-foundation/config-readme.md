---
status: NOT_STARTED
owner: project maintainers
source_refs: []
approval: NOT_APPROVED
---

# Harness Configuration (`.corebase-devflow/config/`)

## Purpose and maintenance

This directory is **project-owned and committed to Git**. `install.sh --upgrade` and `--uninstall` never overwrite files here (`tool-providers.md`, optional `quality-gates.json`).

By contrast, sibling directories inside `.corebase-devflow/` (`bin/`, `devflow_runtime/`, `shared/`, `VERSION`, `manifest.json`) are **kit-managed** and checksum-verified—do not hand-edit them. Disposable caches (`cache/`, `local.json`, `telemetry.jsonl`) are gitignored via `.corebase-devflow/.gitignore`.
