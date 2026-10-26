# Install CoreBase DevFlow into another repository

**Status:** The installer deploys complete skill packages, shared standards, central templates, and a host-local, dependency-free Python harness. Live coding-host activation is not independently certified.

## Prerequisites

- Python 3.9 or later and Bash on macOS/Linux.
- An inspected/trusted checkout or extracted distribution of CoreBase DevFlow.
- A target repository with write access.
- A coding host: Codex, Claude Code, or Cursor. The location adapters are configured but real-host activation is **not yet independently certified**.

## Install into Universal Agent Harness

From the **DevFlow source repository**, or invoke its absolute-path script from within the target repository:

```bash
./install.sh --target /path/to/universal-agent-harness --host codex --dry-run
./install.sh --target /path/to/universal-agent-harness --host codex --apply
./install.sh --target /path/to/universal-agent-harness --host codex --validate
```

Supported host destinations:

| Host | Skill directory | Shared references |
| --- | --- | --- |
| Codex | `.agents/skills/devflow-*/` | `.agents/shared/` |
| Claude Code | `.claude/skills/devflow-*/` | `.claude/shared/` |
| Cursor | `.cursor/skills/devflow-*/` | `.cursor/shared/` |

Each skill retains its `SKILL.md`, `references/`, `templates/`, and `examples/`. Its `../../shared/...` references resolve relative to that host's skill directory. A host-local copy of `specharness/*.py` and canonical `templates/` is installed to `.<host>/devflow-runtime/`, with executable `.<host>/devflow`. This launcher works without a globally installed DevFlow package and uses Python 3.9+. These are managed kit-owned files, not project engineering documents.

From the target repository itself (the backslashes are important for multi-line shell commands):

```bash
bash /Users/thaihai-swe/Desktop/ai-softwarengineer-specharness/install.sh \
  --target . \
  --host codex \
  --apply
./.agents/devflow doctor --root .
```

The installer records owned file hashes in `.specharness/devflow-installations.json`. Re-running it is safe when owned files have not been modified. Unknown or modified files block replacement. Safe replacements retain backups in `.specharness/install-backups/<host>/`. The installed skills and shared reference files are all managed assets; target project documentation remains developer-owned.

## Optional project initialization

Installation and workspace initialization are separate. For existing projects, **prefer install first**, inspect the project, then initialize:

```bash
./install.sh --target /path/to/universal-agent-harness --host codex --apply --init
```

This creates missing DevFlow document scaffolds without overwriting existing documents. For an existing documentation-heavy project, consider using `devflow-product-init` from within the host to review adoption before applying initialization.

## Runtime commands

The runtime is bundled in the target host directory. From the target repository run `./.agents/devflow doctor --root .` (Codex), `./.claude/devflow doctor --root .` (Claude), or `./.cursor/devflow doctor --root .` (Cursor). The script uses `${PYTHON:-python3}`; set `PYTHON=/path/to/python3.9` if needed. Each host installation is independently owned and removable. No global pip install is necessary.

## Upgrade, validate, and uninstall

```bash
./install.sh --target /path/to/project --host codex --dry-run
./install.sh --target /path/to/project --host codex --apply
./install.sh --target /path/to/project --host codex --validate
./install.sh --target /path/to/project --host codex --uninstall
```

Uninstall removes only unmodified, manifest-owned files. Modified or missing paths are reported and preserved. The installer does not delete adopter-owned documents or source code. `--init` scaffolds are never deleted by uninstall. The process is not a full multi-file transaction; in a hard crash, inspect the manifest and backup directory before retrying.

## Validation and limitations

`--validate` checks installed files against the manifest and verifies that all 16 skill entrypoints are present. **It does not prove the coding host loaded a skill or invoked the bundled Python runtime, or that an end-to-end task was executed.** Validate those in the host after installation. No automatic uninstall of an externally installed Python package is provided.

## Try your first skill

Open the target repository in your coding host and ask:

> Use `devflow-product-discover` to review this repository.

For a new project, start with `devflow-product-init`. For a standalone feature, use `devflow-engineering-specify` without needing a milestone.
