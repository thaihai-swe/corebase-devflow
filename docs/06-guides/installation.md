# Install CoreBase DevFlow into another repository

**Status:** Local, manifest-managed installation is implemented for skill assets and shared skill reference files. Actual AI host activation and Python runtime setup are not automatic.

## Prerequisites

- Python 3.11 or later and Bash on macOS/Linux.
- An inspected/trusted checkout or extracted distribution of CoreBase DevFlow.
- A target repository with write access.
- A coding host: Codex, Claude Code, or Cursor. The location adapters are configured but real-host activation is **not yet independently certified**.

## Install into Universal Agent Harness

From the **DevFlow source repository**:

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

Each skill retains its `SKILL.md`, `references/`, `templates/`, and `examples/`. Its `../../shared/...` references resolve relative to that host's skill directory. No copies of the DevFlow engine's Python code are placed into the target repository.

The installer records owned file hashes in `.specharness/devflow-installations.json`. Re-running it is safe when owned files have not been modified. Unknown or modified files block replacement. Safe replacements retain backups in `.specharness/install-backups/<host>/`. The installed skills and shared reference files are all managed assets; target project documentation remains developer-owned.

## Optional project initialization

Installation and workspace initialization are separate. For existing projects, **prefer install first**, inspect the project, then initialize:

```bash
./install.sh --target /path/to/universal-agent-harness --host codex --apply --init
```

This creates missing DevFlow document scaffolds without overwriting existing documents. For an existing documentation-heavy project, consider using `devflow-product-init` from within the host to review adoption before applying initialization.

## Runtime commands

`install.sh` invokes the Python CLI from the source checkout, without requiring a global package install. To run `devflow` from arbitrary directories, install the package in a controlled Python environment (for example, with `python -m pip install -e /trusted/path/to/devflow`) and verify the `devflow` command is available. Do not assume installing skill files also installs the runtime.

## Upgrade, validate, and uninstall

```bash
./install.sh --target /path/to/project --host codex --dry-run
./install.sh --target /path/to/project --host codex --apply
./install.sh --target /path/to/project --host codex --validate
./install.sh --target /path/to/project --host codex --uninstall
```

Uninstall removes only unmodified, manifest-owned files. Modified or missing paths are reported and preserved. The installer does not delete adopter-owned documents or source code. `--init` scaffolds are never deleted by uninstall. The process is not a full multi-file transaction; in a hard crash, inspect the manifest and backup directory before retrying.

## Validation and limitations

`--validate` checks installed files against the manifest and verifies that all 16 skill entrypoints are present. **It does not prove the coding host loaded a skill, that the host can invoke the Python runtime, or that an end-to-end task was executed.** Validate those in the host after installation. No automatic uninstall of an externally installed Python package is provided.

## Try your first skill

Open the target repository in your coding host and ask:

> Use `devflow-product-discover` to review this repository.

For a new project, start with `devflow-product-init`. For a standalone feature, use `devflow-engineering-specify` without needing a milestone.
