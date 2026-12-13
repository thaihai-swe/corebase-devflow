# Installation, Configuration & Troubleshooting

Complete setup guide covering host installation, configuration, optional tool providers, and troubleshooting.

## Installation

Run `bash /path/to/kit/install.sh --target /path/to/project`. Plain standard-library Python 3.9 or later is required for the installer, local runtime CLI, and maintainer tests. There are no third-party dependencies (`uv` or `pip install` is not required). Installed Markdown skills do not require Python.

### Installer options

`--host HOST_OR_DIRECTORY`, `--target PATH`, `--apply`, `--upgrade`, `--dry-run`, `--validate`, `--uninstall`, `--template-diff`, `--init`, `--no-init`, `--host-policy`, and `--no-host-policy`.

- Defaults: `--host codex` (`.agents`), current directory, `--apply`, and `--init` enabled.
- Declarative host surfaces (`HOST_SURFACES`): `--host codex` (`.agents`), `--host claude` (`.claude`, injecting `disable-model-invocation: true` and `allowed-tools` derived from each skill's `tool_profile`), `--host opencode` (`.opencode`), or any custom project-relative host directory.
- `--upgrade` preserves custom adopter files and skips re-scaffolding (`--no-init`), updating managed kit files atomically and recording the kit version in `.corebase-devflow/VERSION`.
- `--template-diff` compares starter templates against adopter docs (`MISSING`, `UNCHANGED`, or `CUSTOMIZED`) without writing.
- Modes (`--apply`, `--upgrade`, `--dry-run`, `--validate`, `--uninstall`, `--template-diff`) are mutually exclusive.

### Installed layout and ownership

Skills install into `<host>/skills/`. Shared contracts, the stdlib runtime package (`runtime/devflow_runtime/`), schemas, and POSIX/Windows launchers (`corebase-devflow` and `corebase-devflow.cmd`) install once under `.corebase-devflow/`.

- `.corebase-devflow/manifest.json` records SHA-256 hashes for each registered host and the shared runtime. Unowned or locally modified managed files block upgrades and uninstall instead of being overwritten.
- `.corebase-devflow/VERSION` stores the installed kit version and schema versions (`corebase-devflow doctor` displays it).
- `.corebase-devflow/.gitignore` ignores machine-local overrides (`.corebase-devflow/local.json`) so developer preferences never leak into Git.
- `.corebase-devflow/paths.json` (optional, committed) overrides default `docs/` and `artifacts/` directories for monorepos or custom layouts.
- Uninstalling one host preserves `.corebase-devflow/` while another registered host remains installed.
- Apply, upgrade, and uninstall share a per-project OS lock. The empty `.corebase-devflow/.devflow-install.lock` file stays after the last uninstall so waiting installers use the same lock. The OS releases the lock when the installer exits.

From the adopter project root, invoke the local launcher directly:

```bash
./.corebase-devflow/bin/corebase-devflow --help
./.corebase-devflow/bin/corebase-devflow doctor
./.corebase-devflow/bin/corebase-devflow context get --file src/module.py --symbol function_name --format slim
./.corebase-devflow/bin/corebase-devflow check --work-id FEAT-001
```

Windows users can invoke `.\.corebase-devflow\bin\corebase-devflow.cmd`. For an unqualified `corebase-devflow` command in the current shell, opt in with `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"`. The installer never modifies shell profiles.

### Project scaffolding and stack detection

Default `--init` creates `AGENTS.md`, `docs/README.md`, project-foundation starters under `docs/project/` (including `project-profile.md` with auto-detected stack metadata when unambiguous), project-owned knowledge starters, and empty `artifacts/`. Every starter begins `NOT_STARTED` and unapproved.

Initialization is conservative: symlinks under `docs/` suppress foundation writes and report `reconciliation_paths` in JSON output; existing regular files under `docs/` are preserved while only missing starters are created. Use `--no-init` to skip scaffolding or keep intentional deletions. On apply/upgrade, existing `docs/`, `artifacts/`, and application tests are never overwritten or moved.

### Recommended `.gitattributes`

Keep PR diffs focused on application code and work artifacts by marking generated kit files in the adopter repository's `.gitattributes`:

```gitattributes
.corebase-devflow/** linguist-generated=true
.agents/skills/** linguist-generated=true
.claude/skills/** linguist-generated=true
.opencode/skills/** linguist-generated=true
```

### Team Git and onboarding checklist

1. Commit `.corebase-devflow/` (excluding `.corebase-devflow/local.json`, ignored via `.corebase-devflow/.gitignore`), `<host>/skills/`, `AGENTS.md`, and `docs/project/`.
2. Decide per team whether `artifacts/work/<work-id>/` lives on feature branches until merge, stays in `artifacts/work/`, or moves to `artifacts/archive/` after `corebase-devflow workflow archive-check --work-id ID`.
3. Configure stack checks once with `corebase-devflow quality init --stack python|node|go|rust` (or edit `.corebase-devflow/config/quality-gates.json`).
4. Run `corebase-devflow doctor` after cloning or upgrading to confirm runtime integrity and kit version alignment across hosts.
5. For upgrades across teams, one maintainer runs `install.sh --target . --upgrade` for each registered host and commits the resulting diff.

### Maintainer commands

From the kit source repository (plain Python 3.9+, zero dependencies):

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 -m unittest discover -s tests -v
```

Maintainer-only assessment, pilot evaluation, and test suites stay in the source kit and are not copied into adopter repositories.

---

## Configuration and ownership

**Install flags:** `--target` (default current directory); `--host codex|claude|opencode|custom-project-relative-path`; `--apply` (default), `--upgrade`, `--dry-run`, `--validate`, `--uninstall`, `--template-diff`; `--init` (default), `--no-init`; `--host-policy` (default), `--no-host-policy`. `PYTHON` chooses an installed Python 3.9+ executable for the shell wrapper.

There is no DevFlow runtime configuration registry. The canonical repository profile lives in `docs/project/project-profile.md`; optional local providers in `.corebase-devflow/config/tool-providers.md`; managed asset ownership in `.corebase-devflow/manifest.json`. The latter is a checksum manifest, not a project workflow state file. If the project already has its own documents, the installer preserves them. See [installation](installation-and-setup.md), [target layout](../reference/artifacts.md) and [host integration](../specs/system-design.md).

---

## Optional providers and host integration

Start with no providers. Add only the tool that addresses a measured need:

| Need | Setting → provider | Integration |
|---|---|---|
| Large tool output | `context-optimization` → [context-mode](../../workspace-assets/project-foundation/providers/context-mode.md) | Local host plugin only. No hosted Gateway, plugin installation or hook management by DevFlow. |
| Structural dependency analysis | `code-intelligence` → [gitnexus](../../workspace-assets/project-foundation/providers/gitnexus.md) | Explicit CLI actions. Confirm graph freshness against source. |
| Additional review | `code-review` → [open-code-review](../../workspace-assets/project-foundation/providers/open-code-review.md) | Advisory; evaluate extra findings against cost before adopting. |

`providers list --preferred` shows these three for the bundled catalog. Plain `list` includes compatibility adapters. Existing `review` settings are read as `code-review`; use one key only. Keep older `mcp` settings if needed, but Codebase Memory MCP is deprecated. Move Ruff into project-native checks before switching its historical `code-intelligence` slot to GitNexus. Confirm equivalent lint gates before deselecting it. Upgrades never rewrite project settings. If a project shadows the bundled registry, compare it explicitly before enabling new actions.

Providers are off by default. Adopters select them in `.corebase-devflow/config/tool-providers.md`; the kit source catalogs supported commands in [`shared/schemas/tool-providers-registry.json`](../../shared/schemas/tool-providers-registry.json). Example provider-reference documents are available in [`workspace-assets/project-foundation/providers/`](../../workspace-assets/project-foundation/providers/). They are included in the release but are not copied by normal initialization; the registry's guide paths are optional project-owned destinations.

```bash
./.corebase-devflow/bin/corebase-devflow providers list --root /path/to/project
./.corebase-devflow/bin/corebase-devflow providers check --root /path/to/project --provider open-code-review
```

### Enabling `open-code-review` (`ocr`) in `devflow-quality-verify`

1. Install `@alibaba-group/open-code-review` (`npm install -g @alibaba-group/open-code-review`).
2. Enable it in `.corebase-devflow/config/tool-providers.md`:
   ```yaml
   providers:
     code-review:
       active: open-code-review
       mode: optional   # optional -> DEFERRED if missing; required -> BLOCKED (exit 3)
   ```
3. Only after registry review and permission, during `devflow-quality-verify` (Axis 2), run `delegate-preview` (recommended — zero external API keys; `ocr` prepares diff/rules for your host agent) or `run` (external OCR model; separate consent required) with `--work-id` to save a redacted evidence log + SHA-256:
   ```bash
   ./.corebase-devflow/bin/corebase-devflow providers run --root . --provider open-code-review \
     --action delegate-preview --work-id FEAT-001 --trust-project-registry
   ```
4. Cite the saved `evidence_path` and triage findings (`BLOCKER | MAJOR | NIT`) in `verification-report.md`. See the full [open-code-review guide](../../workspace-assets/project-foundation/providers/open-code-review.md).

The utility may run explicitly selected provider actions only when requested and authorized. Executable presence is not a guarantee of working configuration; the utility installs no dependencies and creates no sandbox. Consult the provider's official documentation for current API and prerequisites. Host-native MCP and coding-host integrations remain the responsibility of the host.

Provider commands run without interactive input and share a 512,000-byte capture limit across stdout and stderr. With `--work-id`, each run writes its own redacted evidence, including timeouts and output-limit interruptions. On POSIX the runtime terminates the command's process group on interruption. On Windows it terminates the direct child. The host controls permissions and any stronger process isolation.

See [integration design](../specs/system-design.md) and [project template](../../workspace-assets/project-foundation/tool-providers.md).

---

## Troubleshooting

| Symptom | Likely cause | Safe action |
|---|---|---|
| Installer reports Python is missing or too old | The installer requires Python 3.9 or later | Check `python3 --version`; use a supported Python interpreter |
| Installer blocks a package path | The path is unowned, modified, or conflicts with a project file | Read the reported paths. Back up and review each file. Do not overwrite it to bypass the check |
| `--validate` reports missing files | The manifest or an installed skill/shared file is missing or changed | Review the report, then run apply only after resolving conflicts |
| Skills do not appear in the host | The host may not discover `.agents/skills/` or may need a reload | Check host-specific skill discovery instructions and confirm the installed path |
| A skill cannot read a procedure or template | The host loaded only part of the skill package, or access is restricted | Confirm that the full `skills/<name>/` directory is installed and readable |
| A requested command was not run | Host permission is missing, or the command is not approved | Request permission or report `BLOCKED` / `NOT_RUN`; do not claim a result |
| A report says PASS without command output | The report has no execution evidence | Mark the check `NOT_RUN` until an authorized host actually runs it |
| A source or requirement changed after review | Downstream artifacts may be stale | Compare source and artifact revisions, mark impacted work for review, and rerun relevant checks |
| An old `.devflow` manifest or runtime files exist | The new installer does not migrate or remove old installations | Back up and inventory them. Keep them untouched until a person approves a migration or cleanup plan |

The installer preserves project documents and blocks modified or unowned package files. Do not paste secrets or untrusted project files into external issue reports.
