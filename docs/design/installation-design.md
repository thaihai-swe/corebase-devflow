# Installer and package ownership design

**Authority:** technical design derived from [`tools/install_skills.py`](../../tools/install_skills.py); operational commands are in [installation](../user-guide/installation.md).

## Inputs and modes

`install.sh` invokes Python 3.9+ and delegates to `install_skills.py`; flags include `--target` (default `.`), `--host` (default `codex`), and mutually exclusive `--apply` (default), `--dry-run`, `--validate`, `--uninstall`, with `--no-init` to omit scaffolding. Aliases: `codex` → `.agents`, `claude` and `claude-code` → `.claude`. Custom host roots must be safe project-relative paths.

## Package ownership

The managed file set separates `<host>/skills/` (host discovery) from one project-root `.corebase-devflow/` (shared context harness, validators, contracts, and launcher). `.corebase-devflow/manifest.json` records SHA-256 ownership for each host and common files; the manifest is not a work-state or approval database. A host uninstall never removes the shared runtime while another managed host depends on it. The launcher dispatches Python 3.9+ read-only inspection, explicit task-state operations, authorized quality checks and trusted provider actions; it never invokes a skill. Unowned or modified managed paths block changes; project-owned scaffolds remain untouched. Maintainer-only utilities and host policy files removed from the kit are not installed.

## Write semantics and failures

Validate host/manifest paths and preflight conflicts before apply. Write managed files atomically, preserve locally modified files by blocking replacement, and attempt compensation on a caught exception. Crash durability, concurrent installer coordination and migration of unrelated legacy manifest formats are **not guaranteed**. Re-run `--validate` and inspect managed hashes after abnormal termination. `--dry-run` must not modify the target.

## Project scaffold

The installer creates missing project document folders and copies top-level starter files from [`workspace-assets/project-foundation/`](../../workspace-assets/project-foundation/). Its `providers/` guide templates remain source/release reference material. Source kit `docs/` are **never** installed as kit documentation. Initialization creates an empty `artifacts/`, not a root milestone directory, optional coordination folders, or work-stage placeholders. Existing root `milestones/`, legacy `development-steps/`, and artifact content remain untouched; migration is explicitly owner-approved, never automatic. See [target project structure](../reference/target-project-structure.md).

`PROJECT_DOCUMENTS` in `runtime/common.py` is the sole authoritative package mapping for the 11 starters and their maintaining workflows. Installer output, lifecycle diagnostics and package validation use this mapping. No mapping or document registry is persisted in adopter projects. Foundation links are checked against installed destinations; the source folder is intentionally flat.

Before initializing project files, inspect the documentation layout. Numbered legacy folders suppress all foundations. Unrecognized Markdown outside default destinations and supported extension areas, or a nested directory symlink, also suppresses foundations and reports `initialization.reconciliation_paths`. This conservative rule may defer harmless missing documents; it avoids guessing whether custom documents already provide the same authority. Managed installation still proceeds with its normal ownership checks. A partial default layout is filled only at absent paths. Default `--init` also recreates missing starters on reapply; `--no-init` preserves deliberate omissions. `--template-diff` is read-only and reports initialization suppression rather than implying a comparison occurred. Existing files remain project-owned and are never refreshed from template changes automatically.

The installer copies task utilities plus `pyproject.toml` and `uv.lock`, without third-party source. Explicit `uv sync --locked --project .corebase-devflow` installs dependencies into an isolated runtime virtual environment. Installation itself remains offline. Generated environments are excluded from managed ownership and release archives and survive upgrades/uninstall. Schema and receipt contracts are described in [task workflow](../../shared/task-workflow.md).


Source runtime modules and installed runtime files have identical relative layouts. Maintainer `tools/` compatibility entry points are not installed. Impact, quality and provider entry points are shared across supported hosts. Distribution archive generation is outside the DevFlow runtime and source maintenance tools. The installer-managed ownership manifest remains mandatory for safe update and uninstall operations.

Installation planning hashes each existing managed file once per pass and reuses the comparison for validation. Reinstallation preserves an identical manifest without replacing it. Ownership checks, conflict handling and atomic writes for changed content remain unchanged.
