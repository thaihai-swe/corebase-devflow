# Installation

Run `bash /path/to/kit/install.sh --target /path/to/project`. Python 3.9 or later is required for the installer, provider utility, and maintainer Python checks. Installed Markdown skills do not require Python.

Options: `--host HOST_OR_DIRECTORY`, `--target PATH`, `--apply`, `--dry-run`, `--validate`, `--uninstall`, `--init`, and `--no-init`. The default is `codex` (mapped to `.agents`), current directory, apply, and scaffolding enabled. `--host claude` maps to `.claude`; custom project-relative paths remain supported. Modes are mutually exclusive.

Skills and shared files are copied into the host directory. `<host>/.devflow-skills.json` stores package checksums. It contains no engineering state. Re-run apply for an upgrade; changed or unowned package paths block it. If apply reports a locally changed managed file, copy that file outside the host directory, then re-run apply to restore the package version. Review and merge any saved edits afterward. Keep the manifest: deleting it does not reset ownership, and existing files then block installation as unowned. Before uninstall, move any locally changed managed files outside the host directory; uninstall also blocks on those files. Uninstall removes only unchanged owned package files and the manifest. Empty directories may remain.

When an upgrade replaces an owned package file, the installer saves the previous bytes under `<host>/.devflow-install-backups/`. Backups are not manifest-owned. Uninstall leaves them in place. The backup path is reused on a later upgrade of that file, so keep a separate copy if you need backup history. Review backups before removing them.

Default scaffolding creates the engineering directory layout, missing foundation files, documentation navigation, memory index, `AGENTS.md`, and a product-definition starter. Other documents are created by skills when needed. Existing documents are preserved. Use `--no-init` to skip scaffolding.

A legacy `.devflow/devflow-installations.json` does not block operations. The installer does not read, migrate, or remove it. It also does not remove old runtime files or adopt files recorded by the legacy manifest. Existing package files without a current ownership manifest still block installation.

For an existing installation, first back up the project and inspect the old manifest, host files, runtime files, and backups. Do not delete or adopt files automatically. If the current host directory has conflicts, choose a host directory that the AI host discovers, or resolve the conflicts manually after reviewing ownership and changes.

Use a dedicated host directory. Host discovery differs by product; installing files does not prove that the host can load them.

## Write protection

Managed files and the manifest use atomic replacement. Failed apply operations restore captured package and scaffold contents. Empty directories and backup files can remain. This is a single-writer installer; concurrent installation is not supported. Legacy migration and the previous uninstall compatibility behavior still require review.

## Installer ownership and configuration

The installer supports `--target` (default `.`), `--host` (default `codex`, resolved to `.agents`), `--no-init`, and mutually exclusive `--apply`, `--dry-run`, `--validate`, and `--uninstall` modes. Set `PYTHON` to select a Python 3.9+ interpreter. The host path must remain within the project and outside protected directories. Managed assets are `<host>/skills/`, `<host>/shared/`, and `<host>/.devflow-skills.json`; project documents in `docs/` remain project-owned. No project workflow runtime or task database is created.

## Maintainer commands

```bash
python3 tools/context_harness_selftest.py  # focused checks; removed legacy tests/ are not part of this version
python3 tools/check_contracts.py
python3 tools/validate_artifacts.py --help
python3 tools/build_release.py --output /tmp/corebase-devflow.zip
```

These tools validate structure or package behavior; none establishes semantic correctness of engineering decisions.

## Manual invocation files

All 16 managed skill bundles include `references/contract.json`; the user-removed `agents/openai.yaml` files are not supplied or recreated. Each `SKILL.md` includes Claude Code's `disable-model-invocation: true`. Included skill files are copied under the existing `<host>/skills/` tree and tracked by the same manifest; none starts a skill automatically. For unknown hosts, confirm how invocation and frontmatter are interpreted and keep user authorization explicit. The kit does not verify a real host's behavior during offline installation.
