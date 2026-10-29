# Installer and package ownership design

**Authority:** technical design derived from [`tools/install_skills.py`](../../tools/install_skills.py); operational commands are in [installation](../06-user-guide/installation.md).

## Inputs and modes

`install.sh` invokes Python 3.9+ and delegates to `install_skills.py`; flags include `--target` (default `.`), `--host` (default `codex`), and mutually exclusive `--apply` (default), `--dry-run`, `--validate`, `--uninstall`, with `--no-init` to omit scaffolding. Aliases: `codex` → `.agents`, `claude` and `claude-code` → `.claude`. Custom host roots must be safe project-relative paths.

## Package ownership

The managed file set is `<host>/skills/` and `<host>/shared/`. SHA-256 values are stored in `<host>/.devflow-skills.json`. The manifest is **not** a task, conversation or approval store. Existing unowned or modified managed paths are conflicts. Scaffolds such as project `AGENTS.md`, `docs/` and `artifacts/` become project-owned and are preserved on upgrade/uninstall.

## Write semantics and failures

Validate host/manifest paths and preflight conflicts before apply. Write managed files atomically, maintain backups of replaced owned files, and attempt compensation on a caught exception. Crash durability, concurrent installer coordination and seamless migration of legacy manifests are **not guaranteed**. Re-run `--validate` and inspect managed hashes after abnormal termination. `--dry-run` must not modify the target.

## Project scaffold

The installer creates missing project document folders and copies starter files from [`workspace-assets/`](../../workspace-assets/). Source kit `docs/` are **never** installed as kit documentation. See [target project structure](../reference/target-project-structure.md).
