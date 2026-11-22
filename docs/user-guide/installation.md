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

Default scaffolding creates `AGENTS.md`, `docs/README.md`, five project-foundation starter files under `docs/project/` (including `project-profile.md`), project-owned knowledge starters, and parent directories for `docs/` and one empty root-level `artifacts/`. All starter content remains `NOT_STARTED` or otherwise explicitly unapproved. Project-wide requirements are conditional knowledge, not a prerequisite to invent for standalone work. Work records, optional milestone/release folders, discovery documents, verification and engineering records are generated only during explicitly invoked workflows; no stage placeholders are scaffolded. Existing root `milestones/`, legacy `development-steps/`, and existing `artifacts/` content are preserved. Artifact content is not inherently legacy; migration is explicit. Existing project-owned files, including legacy `project-context.md` and older step plan locations, are preserved, not moved or overwritten. Use `--no-init` to skip project scaffolding.

The [verified foundation tree](../reference/target-project-structure.md#default-foundation) lists all 11 documentation starters. Their source is `workspace-assets/project-foundation/`; the kit's own docs are not adopter templates. Provider guides remain available as optional templates and are not copied automatically. Every documentation starter begins NOT_STARTED / NOT_APPROVED and includes purpose, maintaining workflow, required/conditional content, sources, unknowns and review guidance.

Initialization is conservative for existing documentation. Numbered folders, nonstandard Markdown outside supported extension areas, and nested documentation directory symlinks suppress project foundations. JSON output reports `initialization.enabled`, its reason and `reconciliation_paths`. Review existing authority and paths before creating missing foundations; no content is moved, merged or approved automatically. Custom layouts can always use `--no-init`. A partial default layout receives missing files while existing content is preserved. Reapply uses `--init` by default and can recreate deleted starters; use `--no-init` on upgrades or second-host installation to retain intentional deletions. `--validate --no-init` checks managed integrity independently of foundation presence.

The installer recognizes the immediately preceding `<host>/.devflow-skills.json` ownership format and safely migrates unchanged owned host `tools/` and `shared/` files into the central runtime on apply. Modified legacy-owned files or unowned paths block migration. The older unrelated `.devflow/devflow-installations.json` is not adopted. Back up a project before migrating old installations. The installer does not create an application `tests/` directory or modify the target project's existing automated tests.

Use a dedicated host directory. Skill discovery differs by host; successful installation does not prove the host has loaded any skill.

## Write protection and ownership

The central manifest tracks each registered host and the common runtime separately. Managed files use atomic writes; a failed apply restores previously captured contents where possible. Scaffolds are project-owned: subsequent upgrades never overwrite existing project documents. This is a single-writer installer, not a concurrent package manager. No agent orchestration process, context service, or task database is installed.

The default host alias is `codex` → `.agents`; `claude` → `.claude`. `--no-init` skips project scaffolding. `--validate` checks installation integrity, and `--uninstall` removes only the selected host's unchanged managed files; the shared runtime is removed after the final registered host is uninstalled. If you have multiple hosts, keep their installed versions aligned by applying the latest kit to each host.

## Maintainer commands

```bash
uv sync --locked
uv run --no-sync python tools/check_contracts.py
uv run --no-sync python tools/validate_artifacts.py --help
uv run --no-sync python tools/build_release.py --output /tmp/corebase-devflow.zip
```

Maintainer-only packaging, assessment, provider and self-test scripts stay in the source kit. The installed runtime contains the allowlisted context, validation, assurance and task utilities, launcher, shared contracts, and dependency declaration/lockfile. No removed Codex policy file or `tests/` directory is recreated. If Python is unavailable, automated checks must be reported NOT_RUN.


Template differences can be inspected without modifying project-owned documents using `uv run --no-sync python tools/install_skills.py --target /path/to/project --host codex --template-diff`. The comparison reports MISSING, UNCHANGED, or CUSTOMIZED and never overwrites existing starter files.

Installation remains offline and preserves host defaults. Install uv separately, then explicitly prepare the runtime environment from the adopter project root:

```bash
uv sync --locked --project .corebase-devflow
```

This installs the locked YAML dependency into `.corebase-devflow/.venv`. The launcher prefers this environment; otherwise it uses `PYTHON` or `python3` for standard-library utilities. Commands needing YAML return the setup command if the selected interpreter lacks it. No installer or launcher command downloads dependencies automatically. Initial setup needs package access or a populated uv cache; use `--offline` with a populated cache. After upgrades that change the lockfile, rerun the same setup command. The application environment is untouched. Generated environments are not installer-owned and remain after uninstall; remove them separately if no longer needed. See [canonical task runtime](../../shared/task-workflow.md).

The shared context harness includes the planner CLI, bounded source retrieval and canonical task/evidence projection modules. They use the same explicit uv environment and are copied for every supported host. They create no context database or task-state ledger. See [progressive context](../../shared/context-selection.md#three-retrieval-levels-within-the-eight-phases).

The kit's source CI recipe validates Python 3.9 and a recent Python version; it is not deployed into adopter repos. The route, preview, convergence and assembly utilities are manifest-owned runtime files. Use the same upgrade/uninstall rules; the existing project SRS, artifacts and application tests remain project-owned.
