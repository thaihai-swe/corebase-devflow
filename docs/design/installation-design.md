# Installer and package ownership design

**Authority:** technical design derived from [`tools/install_skills.py`](../../tools/install_skills.py); operational commands are in [installation](../user-guide/installation.md).

## Inputs and modes

`install.sh` invokes Python 3.9+ and delegates to `install_skills.py`; flags include `--target` (default `.`), `--host` (default `codex`), and mutually exclusive `--apply` (default), `--dry-run`, `--validate`, `--uninstall`, with `--no-init` to omit scaffolding. Aliases: `codex` → `.agents`, `claude` and `claude-code` → `.claude`. Custom host roots must be safe project-relative paths.

## Package ownership

The managed file set separates `<host>/skills/` (host discovery) from one project-root `.corebase-devflow/` (shared context harness, validators, contracts, and launcher). `.corebase-devflow/manifest.json` records SHA-256 ownership for each host and common files; the manifest is not a work-state or approval database. A host uninstall never removes the shared runtime while another managed host depends on it. The launcher is a shell wrapper for optional Python 3.9+ read-only tools and never invokes a skill. Unowned or modified managed paths block changes; project-owned scaffolds remain untouched. Maintainer-only utilities, removed `tests/` tree and deleted host policy files are not installed.

## Write semantics and failures

Validate host/manifest paths and preflight conflicts before apply. Write managed files atomically, preserve locally modified files by blocking replacement, and attempt compensation on a caught exception. Crash durability, concurrent installer coordination and migration of unrelated legacy manifest formats are **not guaranteed**. Re-run `--validate` and inspect managed hashes after abnormal termination. `--dry-run` must not modify the target.

## Project scaffold

The installer creates missing project document folders and copies starter files from [`workspace-assets/`](../../workspace-assets/). Source kit `docs/` are **never** installed as kit documentation. Initialization creates an empty `artifacts/`, not a root milestone directory, optional coordination folders, or work-stage placeholders. Existing root `milestones/`, legacy `development-steps/`, and artifact content remain untouched; migration is explicitly owner-approved, never automatic. See [target project structure](../reference/target-project-structure.md).
