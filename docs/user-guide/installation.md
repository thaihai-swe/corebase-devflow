# Installation

Run `bash /path/to/kit/install.sh --target /path/to/project`. Plain standard-library Python 3.9 or later is required for the installer, local runtime CLI, and maintainer tests. There are no third-party dependencies (`uv` or `pip install` is not required). Installed Markdown skills do not require Python.

## Installer options

`--host HOST_OR_DIRECTORY`, `--target PATH`, `--apply`, `--upgrade`, `--dry-run`, `--validate`, `--uninstall`, `--template-diff`, `--init`, and `--no-init`.

- Defaults: `--host codex` (`.agents`), current directory, `--apply`, and `--init` enabled.
- `--host claude` installs into `.claude` with `disable-model-invocation: true` and `allowed-tools` derived from each skill's `tool_profile`. Custom project-relative host directories remain supported.
- `--upgrade` preserves custom adopter files and skips re-scaffolding (`--no-init`), updating managed kit files atomically and recording the kit version in `.corebase-devflow/VERSION`.
- `--template-diff` compares starter templates against adopter docs (`MISSING`, `UNCHANGED`, or `CUSTOMIZED`) without writing.
- Modes (`--apply`, `--upgrade`, `--dry-run`, `--validate`, `--uninstall`, `--template-diff`) are mutually exclusive.

## Installed layout and ownership

Skills install into `<host>/skills/`. Shared contracts, the stdlib runtime package (`runtime/devflow_runtime/`), schemas, and POSIX/Windows launchers (`corebase-devflow` and `corebase-devflow.cmd`) install once under `.corebase-devflow/`.

- `.corebase-devflow/manifest.json` records SHA-256 hashes for each registered host and the shared runtime. Unowned or locally modified managed files block upgrades and uninstall instead of being overwritten.
- `.corebase-devflow/VERSION` stores the installed kit version and commit metadata (`corebase-devflow doctor` displays it).
- `.corebase-devflow/.gitignore` ignores machine-local overrides (`.corebase-devflow/local.json`) so developer preferences never leak into Git.
- `.corebase-devflow/paths.json` (optional, committed) overrides default `docs/` and `artifacts/` directories for monorepos or custom layouts.
- Uninstalling one host preserves `.corebase-devflow/` while another registered host remains installed.

From the adopter project root, invoke the local launcher directly:

```bash
./.corebase-devflow/bin/corebase-devflow --help
./.corebase-devflow/bin/corebase-devflow doctor
./.corebase-devflow/bin/corebase-devflow context get --file src/module.py --symbol function_name --format slim
./.corebase-devflow/bin/corebase-devflow check --work-id FEAT-001
```

Windows users can invoke `.\.corebase-devflow\bin\corebase-devflow.cmd`. For an unqualified `corebase-devflow` command in the current shell, opt in with `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"`. The installer never modifies shell profiles.

## Project scaffolding and stack detection

Default `--init` creates `AGENTS.md`, `docs/README.md`, project-foundation starters under `docs/project/` (including `project-profile.md` with auto-detected stack metadata when unambiguous), project-owned knowledge starters, and empty `artifacts/`. Every starter begins `NOT_STARTED` and unapproved.

Initialization is conservative: existing custom documentation layouts suppress foundation writes and report `reconciliation_paths` in JSON output. Use `--no-init` to skip scaffolding or keep intentional deletions. On apply/upgrade, existing `docs/`, `artifacts/`, and application tests are never overwritten or moved.

## Recommended `.gitattributes`

Keep PR diffs focused on application code and work artifacts by marking generated kit files in the adopter repository's `.gitattributes`:

```gitattributes
.corebase-devflow/** linguist-generated=true
.agents/skills/** linguist-generated=true
.claude/skills/** linguist-generated=true
```

## Team Git and onboarding checklist

1. Commit `.corebase-devflow/` (excluding `.corebase-devflow/local.json`, ignored via `.corebase-devflow/.gitignore`), `<host>/skills/`, `AGENTS.md`, and `docs/project/`.
2. Decide per team whether `artifacts/<work-id>/` lives on feature branches until merge, stays in `artifacts/`, or moves to `artifacts/archive/` after `corebase-devflow workflow archive-check --work-id ID`.
3. Configure stack checks once with `corebase-devflow quality init --stack python|node|go|rust` (or edit `.corebase-devflow/quality.json`).
4. Run `corebase-devflow doctor` after cloning or upgrading to confirm runtime integrity and kit version alignment across hosts.
5. For upgrades across teams, one maintainer runs `install.sh --target . --upgrade` for each registered host and commits the resulting diff.

## Maintainer commands

From the kit source repository (plain Python 3.9+, zero dependencies):

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 -m unittest discover -s tests -v
```

Maintainer-only assessment, pilot evaluation, and test suites stay in the source kit and are not copied into adopter repositories.
