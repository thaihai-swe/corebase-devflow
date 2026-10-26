# Installing CoreBase DevFlow in Another Repository

**Python:** 3.9 or newer. **Required option:** `--host` (`codex`, `claude`, or `cursor`).

From **inside the target repository**, run the DevFlow installer by its absolute path:

```bash
bash /path/to/ai-softwarengineer-specharness/install.sh --host codex
```

Defaults are **`--target . --apply --init`**: the current working directory is the target; the kit is installed and the project workspace is initialized safely. The installer resolves its own source from its script directory, not from the current working directory.

The expanded equivalent is:

```bash
bash /path/to/ai-softwarengineer-specharness/install.sh \
  --target . \
  --host codex \
  --apply \
  --init
```

## Operations

```bash
# Review without writing (also previews workspace scaffolding)
bash /path/to/devflow/install.sh --host codex --dry-run

# Full installation (default; target current directory)
bash /path/to/devflow/install.sh --host codex

# Install without initializing documents
bash /path/to/devflow/install.sh --host codex --no-init

# Check installation integrity
bash /path/to/devflow/install.sh --host codex --validate

# Remove installed assets while preserving other hosts and developer-owned files
bash /path/to/devflow/install.sh --host codex --uninstall
```

`--target /absolute/project/path` remains supported. `--apply` and `--init` may be specified explicitly.

## Installed layout

- `.agents/skills/devflow-*/` for Codex (or the equivalent host directory).
- `.agents/shared/` for Codex (or equivalent host shared references).
- **`.devflow/devflow`**: single project-local Bash launcher shared across hosts.
- **`.devflow/devflow-runtime/specharness/`**: project-local Python harness (internal import name preserved).
- **`<host>/skills/devflow-*/templates/`**: canonical skill-owned artifact templates.
- **`.devflow/devflow-installations.json`**: managed-file hashes, by host.
- **`.devflow/project.json`**: runtime state, created by workspace initialization.
- `docs/` and `AGENTS.md`: developer-owned engineering scaffolds, only created if absent.

Run the local CLI with `./.devflow/devflow --help` or `./.devflow/devflow doctor --root .`.

The internal Python module continues to be named `specharness` for import compatibility; **no `.specharness` directory is created** by new installations. A detected legacy `.specharness` directory is archived to `.devflow/legacy-specharness-backup`; prior `project.json` is transferred only when no conflicting new state exists. Old host assets are not silently removed, and conflicting files block installation.

## Safety

The installer compares SHA-256 hashes to avoid overwriting developer edits, backs up managed replacements under `.devflow/install-backups/`, and preserves shared runtime assets while another host still uses them. `--dry-run` is non-mutating. A first-time workspace initialization creates documents with `NOT_STARTED` status, not fictional approved requirements.

Host activation still requires testing inside the chosen coding host. Commands use `${PYTHON:-python3}`; use a Python 3.9+ interpreter. No global pip installation is necessary.
