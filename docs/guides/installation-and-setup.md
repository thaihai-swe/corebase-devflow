# Installation, Configuration & Troubleshooting

Complete setup guide covering host installation, configuration, optional tool providers, and troubleshooting.

## Installation

Run `bash /path/to/kit/install.sh --target /path/to/project`. Plain standard-library Python 3.9 or later is required for the installer, local runtime CLI, and maintainer tests. The Python installer/runtime has no third-party Python dependencies (`uv` or `pip install` is not required). Code-change engineering verification additionally requires the OpenCodeReview CLI and Git; see [OCR delegation setup](#opencodereview-delegation-setup). Installed Markdown skills do not require Python.

### Guided setup

```bash
bash install.sh --target ./my-project
```

Use an existing target directory. In a terminal, this opens a numbered menu. Without `--target`, the current directory is used.

1. Choose install, preview, validate, upgrade, compare templates or uninstall.
2. Choose the host. Existing hosts are marked. Other layouts include custom directories and preview hosts.
3. For installation, preview or comparison choose full, foundation or applicable. For applicable, enter comma-separated topic numbers. Previous choices are offered as defaults. Upgrades and uninstall leave documents alone.
4. For install, preview or upgrade, choose **Native only** (default) or combine **GitNexus**, **Context Mode** and **OpenCodeReview** by entering comma-separated numbers (e.g. `2,3,4`). These choices display setup instructions, not plugin installation. Install and upgrade remember the guide per host. Switching to native hides the guidance; it does not disable existing plugins. Scripts can select `--provider-guide native` or a comma-separated selection such as `--provider-guide gitnexus,context-mode,open-code-review` (legacy `both` still means GitNexus and Context Mode) and read `initialization.provider_steps` in JSON.
5. For Claude Code choose whether to include its host-specific skill policy when offered.
6. For install or upgrade, choose OCR CLI setup: install/update the latest package globally, use an existing executable (default), or skip. Before confirmation, the installer shows the npm command, registry, global prefix and package script disclosure. No OCR model credentials are configured.
7. Review the target and selections. Type `y` to authorize the selected changes, including OCR installation if selected. Enter at confirmation declines; `q`, Ctrl+C or EOF cancels the menu.

For automation use `--non-interactive` for JSON defaults. Providing explicit host, operation, document or policy options also bypasses menus. Local runs without terminal input or output default to JSON. Use `--interactive` with only `--target` to force the menu when feeding answers to the local installer.

### Installer options

`--host HOST_OR_DIRECTORY`, `--target PATH`, `--apply`, `--upgrade`, `--dry-run`, `--validate`, `--uninstall`, `--template-diff`, `--docs`, `--topic`, `--host-policy`, `--no-host-policy`, and mutually exclusive `--install-ocr`, `--ocr-executable PATH`, `--skip-ocr`.

- Defaults: `--host codex` (`.agents`), current directory, `--apply`, and `--docs foundation` on first install. Saved selections take precedence on subsequent runs; older manifests without a selection retain Full.
- Declarative host surfaces (`HOST_SURFACES`): `--host codex` (`.agents`), `--host claude` (`.claude`, injecting `disable-model-invocation: true` and `allowed-tools` derived from each skill's `tool_profile`), `--host opencode` (`.opencode`), or any custom project-relative host directory.
- `--upgrade` preserves custom adopter files and skips re-scaffolding, updating managed kit files atomically and recording the kit version in `.corebase-devflow/VERSION`.
- `--template-diff` compares starter templates against adopter docs (`MISSING`, `UNCHANGED`, or `CUSTOMIZED`) without writing.
- Modes (`--apply`, `--upgrade`, `--dry-run`, `--validate`, `--uninstall`, `--template-diff`) are mutually exclusive.

### Installed layout and ownership

Skills install into `<host>/skills/`. Shared contracts, the stdlib runtime package (`devflow_runtime/`), schemas, and POSIX/Windows launchers (`corebase-devflow` and `corebase-devflow.cmd`) install once under `.corebase-devflow/`.

- `.corebase-devflow/manifest.json` records SHA-256 hashes for each registered host and the shared runtime. Unowned or locally modified managed files block upgrades and uninstall instead of being overwritten.
- `.corebase-devflow/VERSION` stores the installed kit version (`corebase-devflow doctor` displays it).
- `.corebase-devflow/.gitignore` keeps historical `local.json` files ignored. The runtime no longer reads these preferences.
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

### Recover an interrupted install or upgrade

If an apply or upgrade stops unexpectedly, stop other writers and inspect the target diff and `.corebase-devflow/.devflow-install-pending.json`. Check the host, file paths and hashes against the trusted kit you ran. Back up local changes. The receipt is not proof of ownership. If the operation is recognized and the listed managed files belong to that install, **explicitly authorize** recovery by repeating the same command with the same kit and options plus `--recover`. For example, after an interrupted first Codex install:

```bash
bash install.sh --target ./my-project --host codex --apply --recover
bash install.sh --target ./my-project --host codex --validate
```

Recovery resumes the managed plan, not a rollback. It accepts already-written kit bytes, preserves existing project documents and blocks conflicting managed files. For a guided install, pass the original selections as flags. A missing or mismatched receipt, changed options or an unrecognized file requires owner review; do not delete files or edit the receipt to bypass it. This does not recover uninstall or unrelated filesystem changes.

### Project scaffolding and stack detection

```bash
bash install.sh --target ./my-project                         # Foundation (initial default)
bash install.sh --target ./my-project --docs full             # All 26 documents
bash install.sh --target ./my-project --docs applicable --topic design --topic operations
```

**Full** creates every named starter and collection directory. **Foundation** installs Category A only. **Applicable** installs A plus the Category B areas you select with repeated `--topic`: `project`, `product`, `requirements`, `architecture`, `design`, `engineering`, `delivery`, `operations`, `knowledge`. No applicability is inferred. You can add topics later by reapplying with the desired selection.

Every selection installs the same 16 skills and initializes the [canonical engineering workspace](../reference/target-project-structure.md#conditional-engineering-records). Apply and upgrade add missing `work/`, `milestones/`, `releases/` and `archive/` directories under `artifacts/` (or the configured `artifacts_root`). They never populate them with examples, copy existing work or migrate older layouts. Git does not track empty directories; after cloning, reapply to restore missing folders. `--dry-run` previews them, `--validate` checks them, and uninstall leaves them and their contents intact.

The project manifest remembers the choice across hosts. Switching choices never removes files. Delete unused project documents and maintain `docs/index.md` accordingly. Upgrade preserves deletions; applying again restores missing selected starters. Validation checks the selected layout. Existing documents, including customized indexes, are never overwritten.

See [target project structure](../reference/target-project-structure.md) for the exact inventory. Project knowledge starters begin unapproved.

Initialization is conservative: symlinks under `docs/` suppress foundation writes and report `reconciliation_paths` in JSON output; existing regular files under `docs/` are preserved while only missing starters are created. On apply/upgrade, existing `docs/`, `artifacts/`, and application tests are never overwritten or moved.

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
2. Decide per team whether `artifacts/work/<work-id>-<slug>/` lives on feature branches until merge, stays in `artifacts/work/`, or moves to `artifacts/archive/` after `corebase-devflow workflow archive-check --work-id ID`.
3. Configure stack checks once with `corebase-devflow quality init --stack python|node|go|rust` (or edit `.corebase-devflow/config/quality-gates.json`).
4. Run `corebase-devflow doctor` after cloning or upgrading to confirm runtime integrity and kit version alignment across hosts.
5. For upgrades across teams, one maintainer runs `install.sh --target . --upgrade` for each registered host and commits the resulting diff.

## Configuration and ownership

`PYTHON` chooses an installed Python 3.9+ executable for the shell wrapper. See [installer options](#installer-options) for defaults and [maintainer checks](../specs/README.md#verify-changes) for source-only diagnostics.

There is no DevFlow runtime configuration registry. The canonical repository profile lives in `docs/project/project-profile.md`; managed asset ownership in `.corebase-devflow/manifest.json`. The latter is a checksum manifest, not a project workflow state file. If the project already has its own documents, the installer preserves them. See [target layout](../reference/artifacts.md) and [host integration](../specs/system-design.md).

---

## Optional providers and host integration

Most DevFlow work uses native search, editing and project checks. Code-change engineering verification uses OCR delegation as described below. Configure optional plugins **once in the coding host**. Review host permissions, versions, storage, network access and retention before enabling them. Never silently install tools or reindex.

- **[Context Mode](https://github.com/mksglu/context-mode)** — use the local plugin for bulky logs or search results, not for already bounded DevFlow responses. Verify hooks with non-sensitive output and a known failure. Preserve raw evidence, exit codes, approvals, digests and mandatory inputs. Disable hooks in the host if original results are lost. Resume from the current ledger, not transcripts; isolate independent review sessions.
- **[GitNexus](https://github.com/abhigyanpatwari/GitNexus)** — use host MCP directly for structural exploration. Reuse an existing connection. For authorized local setup, upstream `gitnexus analyze --index-only` avoids injecting agent instructions; the host can launch `gitnexus mcp` over stdio. Verify the repository and index freshness. Use the host’s schema for `query`, `context`, `impact` or `detect_changes` only when useful. Confirm relationships in source and fall back to search and diff if unavailable or stale.

- **[OpenCodeReview](https://github.com/alibaba/open-code-review)** — required delegation CLI for code-change engineering verification, with consent-based setup below. OCR supplies files and rules; the host model reviews the changes. It is not a model-free local rule checker.

### OpenCodeReview delegation setup

**First installation:** the guided installer offers **Install**, **Use existing / provide executable path**, and **Skip**. The existing-executable option checks without updating. Only explicit installation consent installs or updates the global OCR package to latest. Installation consent is separate from selecting `--provider-guide open-code-review`; guide selection alone remains non-executable and does not control review applicability.

```bash
# Explicit consent: install OCR globally or update it to the latest npm release
bash install.sh --target ./my-project --host codex --apply --install-ocr

# No installation: check a trusted existing executable
bash install.sh --target ./my-project --host codex --apply --ocr-executable /absolute/path/to/ocr

# Install the kit without even probing OCR
bash install.sh --target ./my-project --host codex --apply --skip-ocr

# Preview only: no npm, OCR or Git commands, writes or network access
bash install.sh --target ./my-project --host codex --dry-run --install-ocr
```

DevFlow installs or updates OpenCodeReview **only through npm**. The equivalent manual command is:

```bash
npm install -g @alibaba-group/open-code-review@latest
```

DevFlow uses `https://registry.npmjs.org` and npm’s configured global prefix. If npm is missing or fails, DevFlow does not try another installer or download a binary directly. The npm package’s own install scripts may fetch a platform binary and checksum from GitHub Releases. `--install-ocr` authorizes those scripts and network access, not a code review. Setup runs outside the target project, clears inherited binary-version overrides so the selected package supplies its matching binary, uses no `sudo`, makes no shell-profile edits, and never installs npm/Node.js automatically. An explicit `--install-ocr` may update a pre-existing global OCR; existing-executable checks never do. Install/upgrade without the flag only checks an existing OCR; it never downloads one. These options are invalid for validate, uninstall and template comparison.

Setup checks `ocr --version`, both delegation subcommands' help/JSON capabilities, and Git >= 2.41. OCR >= 1.9.0 with JSON delegation is required; each installed release must pass the same capability checks. No preview of project files, native `ocr review`, model connectivity test, provider configuration, API-key request, MCP setup or upstream skill installation is performed. `READY` establishes CLI capabilities, **not** a completed review or tested host behavior. Fixture tests do not establish live upstream compatibility.

JSON results separate `kit_status` from `ocr_setup.status`. Missing OCR without an explicit setup request is `UNAVAILABLE`; explicit skip is `SKIPPED`. A failed explicitly requested install/executable check produces overall `PARTIAL`, `kit_status: PASS`, `ocr_setup.status: BLOCKED`, and exit 1. The installed kit remains usable. Timeouts/failures are not retried and may leave a partially installed global package: inspect npm diagnostics and the actual executable before retrying. The kit transaction does not roll back external package-manager changes. Uninstalling DevFlow never removes OCR.

Make the reported executable available on the coding host's PATH, or explicitly supply that trusted path to the reviewer. Executable paths/readiness are environment observations in setup output, not portable manifest configuration; setup does not alter the host's PATH. Recheck in each review environment and after changes. Existing adopter-owned tool documentation is preserved during upgrades; reconcile obsolete local-rule/provider guidance yourself.

**Review behavior:** `devflow-quality-verify` calls `ocr delegate preview --format json` and `ocr delegate rule --format json` for the same workspace/range/commit target. The host model reviews the actual diffs against grouped rules. Every previewed `(path, status)` is accounted for, skips and exclusions are explicit, and evidence is bound to the reviewed snapshot. Missing capabilities, failed commands, incomplete coverage or stale evidence block the affected review. Documentation-only work can record a justified `NOT_APPLICABLE`; specification assessment and unrelated work remain available. Delegation does not replace tests, a fresh independent reviewer session or human approval. The host's normal authentication, costs and data-processing permissions still apply.

### Migration from the provider CLI

**Breaking change:** `providers list`, `providers check`, `providers run` and the Python provider module are retired, including custom registry execution. Before upgrading, inventory old scripts, CI, `.corebase-devflow/config/tool-providers.md` and custom registries. Existing project files and historical receipts remain project-owned, but their settings are no longer interpreted. Host plugins remain independently configured.

1. Move required commands (including any Ruff checks) into project build scripts or CI. Preserve scope, failure behavior and evidence using authorized task checks. Verify parity before upgrading; do not silently drop required gates.
2. Replace codebase-memory-mcp indexing with native search or GitNexus where useful. Disable redundant servers in the host only with permission.
3. OpenCodeReview now participates directly in `devflow-quality-verify` through delegation. Set up the CLI below; old provider registry settings do not enable it. Missing OCR blocks code-change engineering review, not other work. No separate OCR provider/API key or upstream review skill is needed. Host authorization, data boundaries, costs, independent review and original evidence remain required.
4. Replace old discovery calls with host discovery. Remove obsolete project configuration only after maintainer review. If a required check is unavailable, report it as blocked.

## Reconcile a noncanonical workspace

Run `./.corebase-devflow/bin/corebase-devflow doctor` and inspect the reported paths. A work folder directly under the artifact root, an ID without a slug, a nested milestone workspace or an unsupported identifier is not an active workspace. There is no fallback lookup. Resolve duplicate IDs across active and archived work before allocating new IDs.

Before an owner-approved migration, back up the original tree and record the old and proposed paths. Check for destination collisions and review milestone, release, task, source, authorization and evidence references. Do not rewrite historical receipts or hashes. Revalidate affected work after the move; if validation fails, restore the original tree from the backup. Neither the installer nor `doctor --fix-safe` migrates project work.

## Troubleshooting

See [symptoms and safe recovery steps](troubleshooting.md).

## Preview host layouts

`bash install.sh --target /path/to/project --preview-host cursor --dry-run` previews files without enabling a host integration. Replace `--dry-run` with `--apply` only after reviewing ownership. Use the same selector with `--validate`, `--upgrade` or `--uninstall`. Do not combine with `--host`.

| Selector | Project skill directory |
|---|---|
| `copilot` | `.github/skills/` |
| `cursor` | `.cursor/skills/` |
| `kiro` or `kiro-cli` | `.kiro/skills/` (one shared installation; uninstall affects both) |

Only managed-file behavior is tested. Check discovery, invocation, permissions and a bounded read-only skill in your exact host version before adopting. Existing custom `--host` names retain their original directory meaning. No host settings or hooks are required by this installer.

## Reproducible installation and rollback

The quick installer downloads a compressed engineering kit from the [documentation site](https://thaihai-swe.github.io/corebase-devflow/), not the source repository. The kit includes project starters but excludes product guides, diagrams, evaluation fixtures or the website. A failed package download never falls back to a source download.

The hosted checksum detects corruption, not a compromised publisher. For a retained kit set `DEVFLOW_ARCHIVE_URL` and an independently verified `DEVFLOW_SHA256`. Explicit `DEVFLOW_REF` or `DEVFLOW_REPO` without an archive URL selects the legacy full source download instead. For a controlled deployment, obtain a reviewed bootstrap script, the full Git commit and an independently trusted SHA-256 for the **exact archive bytes**. Do not calculate the expected checksum from an untrusted download. Keep a copy of the verified archive: hosting services may recompress archives.

```bash
DEVFLOW_REF="$COMMIT" DEVFLOW_SHA256="$ARCHIVE_SHA256" \
  bash ./bootstrap.sh --target "$PROJECT" --host codex --dry-run
```

Use a 40-character commit ID and a 64-character hex digest. Full commit IDs require the checksum; branch installs verify it only if supplied. For a retained artifact, also set `DEVFLOW_ARCHIVE_URL` to its trusted URL. Review the dry run, then repeat with `--apply` for a new installation or `--upgrade` for an existing one. Use `--validate` afterward. Verification checks archive identity, not publisher identity or authorization.

Before an upgrade, back up the project, including hidden installation files and any local edits. Rehearse in a disposable copy. To roll back a compatible installation, use the previous verified kit with `--upgrade` and then `--validate` for every installed host. Compare managed hashes and project-owned instructions with the backup. Stop on ownership conflicts or incompatible formats; restore the backup rather than overwriting edits. `--uninstall` removes managed files, not historical work or adopter-owned guidance.

### Maintainer checks before publication

1. Record the candidate revision, version, archive digest, environment and test outputs. Run `python3 tools/assess_quality.py --offline-suite` and review the OS/Python matrix. In `website/`, run `npm ci`, `npm run docs:build` and `npm run docs:smoke` with Chrome installed.
2. Check installation, upgrade, rollback and uninstall using the actual retained artifacts. The offline suite checks both local packages and a simulated rollback, not a published release.
3. In disposable repositories, confirm skill discovery and explicit invocation in each authorized host. Record host versions, observed results and any unintended changes. Layout checks alone do not establish behavior. Obtain a budget before live model calls.
4. Obtain owner decisions on licensing, acceptance and release separately. Do not publish on the strength of a passing build alone.
