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

## Configuration and ownership

`PYTHON` chooses an installed Python 3.9+ executable for the shell wrapper. See [installer options](#installer-options) for defaults and [maintainer checks](../specs/README.md#verify-changes) for source-only diagnostics.

There is no DevFlow runtime configuration registry. The canonical repository profile lives in `docs/project/project-profile.md`; managed asset ownership in `.corebase-devflow/manifest.json`. The latter is a checksum manifest, not a project workflow state file. If the project already has its own documents, the installer preserves them. See [target layout](../reference/artifacts.md) and [host integration](../specs/system-design.md).

---

## Optional providers and host integration

DevFlow works with native search, editing and project checks alone. Configure optional tools **once in the coding host**, never through DevFlow. Review host permissions, versions, storage, network access and retention before enabling them. Respect project restrictions; never auto-install or reindex.

- **[Context Mode](https://github.com/mksglu/context-mode)** — use the local plugin for bulky logs or search results, not for already bounded DevFlow responses. Verify hooks with non-sensitive output and a known failure. Preserve raw evidence, exit codes, approvals, digests and mandatory inputs. Disable hooks in the host if original results are lost. Resume from the current ledger, not transcripts; isolate independent review sessions.
- **[GitNexus](https://github.com/abhigyanpatwari/GitNexus)** — use host MCP directly for structural exploration. Reuse an existing connection. For authorized local setup, upstream `gitnexus analyze --index-only` avoids injecting agent instructions; the host can launch `gitnexus mcp` over stdio. Verify the repository and index freshness. Use the host’s schema for `query`, `context`, `impact` or `detect_changes` only when useful. Confirm relationships in source and fall back to search and diff if unavailable or stale.

### Migration from the provider CLI

**Breaking change:** `providers list`, `providers check`, `providers run` and the Python provider module are retired, including custom registry execution. Before upgrading, inventory old scripts, CI, `.corebase-devflow/config/tool-providers.md` and custom registries. Existing project files and historical receipts remain project-owned, but their settings are no longer interpreted. Host plugins remain independently configured.

1. Move required commands (including any Ruff checks) into project build scripts or CI. Preserve scope, failure behavior and evidence using authorized task checks. Verify parity before upgrading; do not silently drop required gates.
2. Replace codebase-memory-mcp indexing with native search or GitNexus where useful. Disable redundant servers in the host only with permission.
3. OpenCodeReview is not a default integration. If an external review is required, arrange it separately with explicit authorization, including any model cost and data transfer. Cite original findings and evidence; a successful command never implies acceptance.
4. Replace old discovery calls with host discovery. Remove obsolete project configuration only after maintainer review. If a required check is unavailable, report it as blocked.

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

## Preview host layouts

`bash install.sh --target /path/to/project --preview-host cursor --dry-run` previews files without enabling a host integration. Replace `--dry-run` with `--apply` only after reviewing ownership. Use the same selector with `--validate`, `--upgrade` or `--uninstall`. Do not combine with `--host`.

| Selector | Project skill directory |
|---|---|
| `copilot` | `.github/skills/` |
| `cursor` | `.cursor/skills/` |
| `kiro` or `kiro-cli` | `.kiro/skills/` (one shared installation; uninstall affects both) |

Only managed-file behavior is tested. Check discovery, invocation, permissions and a bounded read-only skill in your exact host version before adopting. Existing custom `--host` names retain their original directory meaning. No host settings or hooks are required by this installer.
