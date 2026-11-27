# Schema Evolution & Deprecation Policy

CoreBase DevFlow uses explicit `schema_version` fields across all machine-readable contracts (`manifest.json`, `contract.json`, `implementation-tasks.json`, `quality-gates.json`, and pilot observations).

## Rules

1. **Additive changes (minor):** Adding optional fields or new enum values with safe defaults keeps the same `schema_version`.
2. **Breaking changes (major):** Removing fields, narrowing types, or changing semantics increments `schema_version` and removes deprecated code paths in the major release rather than retaining permanent legacy branches.
3. **Zero-dependency persistence:** Canonical task ledgers use `implementation-tasks.json` (schema `"2"`). Existing closed-subset `.yaml` files remain readable via the pure-stdlib YAML reader (`devflow_runtime.tasks.yaml_reader`) without third-party dependencies.
4. **Upgrade safety:** Run `install.sh --target PATH --host HOST --upgrade` to update managed files atomically while preserving project-owned `docs/`, `artifacts/`, and `.corebase-devflow/paths.json`.
