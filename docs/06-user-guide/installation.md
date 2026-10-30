# Installation

Run `bash /path/to/kit/install.sh --target /path/to/project`. Python 3.9 or later is required for the installer, provider utility, and maintainer Python checks. Installed Markdown skills do not require Python.

Options: `--host HOST_OR_DIRECTORY`, `--target PATH`, `--apply`, `--dry-run`, `--validate`, `--uninstall`, `--init`, and `--no-init`. The default is `codex` (mapped to `.agents`), current directory, apply, and scaffolding enabled. `--host claude` maps to `.claude`; custom project-relative paths remain supported. Modes are mutually exclusive.

Skills are installed into `<host>/skills/` for host discovery. Shared contracts, context helpers, artifact validation, and the executable launcher are installed once under the project-root `.corebase-devflow/` directory. `.corebase-devflow/manifest.json` records SHA-256 ownership for each installed host and the common files. Re-running `--apply` updates managed files; unowned or locally modified managed files block upgrades and uninstall rather than being overwritten. Back up intentional edits outside managed paths before retrying. This manifest is not an engineering state database. Uninstalling one host preserves the common utilities while another registered host still uses them. Empty directories can remain.

From the adopter project root, invoke the stable local launcher:

```bash
./.corebase-devflow/bin/corebase-devflow --help
./.corebase-devflow/bin/corebase-devflow context --help
./.corebase-devflow/bin/corebase-devflow context symbol --file src/module.py --name function_name
./.corebase-devflow/bin/corebase-devflow validate artifacts --work-id FEAT-001
```

For an unqualified `corebase-devflow` command in the current shell, opt in to adding the project's launcher to PATH: `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"` (run in the project root). The installer never edits PATH or shell profiles. When changing repositories, refresh this entry; the launcher always uses its own project's runtime. The helper commands operate only inside the manually invoked skill or on explicit developer request. Python 3.9+ is needed for these optional checks.

Default scaffolding creates only `AGENTS.md`, `docs/README.md`, five core project foundation files under `docs/00-project/`, and the initial `artifacts/` directory. Product definitions, memory entries, provider-specific documents, and other engineering directories are created only when needed by a manually invoked skill or explicit project decision. Existing project-owned files and legacy directories are preserved, not moved or overwritten. Use `--no-init` to skip scaffolding.

The installer recognizes the immediately preceding `<host>/.devflow-skills.json` ownership format and safely migrates unchanged owned host `tools/` and `shared/` files into the central runtime on apply. Modified legacy-owned files or unowned paths block migration. The older unrelated `.devflow/devflow-installations.json` is not adopted. Back up a project before migrating old installations. The installer does not recreate deliberately removed host policy files or a `tests/` directory.

Use a dedicated host directory. Skill discovery differs by host; successful installation does not prove the host has loaded any skill.

## Write protection and ownership

The central manifest tracks each registered host and the common runtime separately. Managed files use atomic writes; a failed apply restores previously captured contents where possible. Scaffolds are project-owned: subsequent upgrades never overwrite existing project documents. This is a single-writer installer, not a concurrent package manager. No agent orchestration process, context service, or task database is installed.

The default host alias is `codex` → `.agents`; `claude` → `.claude`. `--no-init` skips project scaffolding. `--validate` checks installation integrity, and `--uninstall` removes only the selected host's unchanged managed files; the shared runtime is removed after the final registered host is uninstalled. If you have multiple hosts, keep their installed versions aligned by applying the latest kit to each host.

## Maintainer commands

```bash
python3 tools/context_harness_selftest.py
python3 tools/runtime_harness_selftest.py
python3 tools/check_contracts.py
python3 tools/validate_artifacts.py --help
python3 tools/build_release.py --output /tmp/corebase-devflow.zip
```

Maintainer-only packaging, assessment, provider and self-test scripts stay in the source kit. The installed runtime contains only the allowlisted `context_harness/cli.py`, `validators/validate_artifacts.py`, launcher, and shared contracts. No removed Codex policy file or `tests/` directory is recreated. If Python is unavailable, automated checks must be reported NOT_RUN.




The default initialized project now includes non-destructive, `NOT_STARTED` starter documents in `docs/01-product/`, `docs/02-requirements/`, `docs/03-architecture/`, `docs/04-design/`, and `docs/05-delivery/`. These are project-owned and are never overwritten on reinstall. Work-specific documents and decisions are still created only by manually invoked skills.

Template changes can be inspected without modifying project-owned documents using `python3 tools/install_skills.py --target /path/to/project --host codex --template-diff` from the kit checkout. The comparison reports MISSING, UNCHANGED, or CUSTOMIZED and never overwrites existing starter files.
