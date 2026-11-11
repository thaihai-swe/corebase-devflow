# Configuration and ownership

**Install flags:** `--target` (default current directory); `--host codex|claude|custom-project-relative-path`; `--apply` (default), `--dry-run`, `--validate`, `--uninstall`; `--init` (default), `--no-init`. `PYTHON` chooses an installed Python 3.9+ executable for the shell wrapper.

There is no DevFlow runtime configuration registry. The canonical repository profile lives in `docs/00-project/project-profile.md`; optional local providers in `docs/00-project/tool-providers.md`; managed asset ownership in `.corebase-devflow/manifest.json`. The latter is a checksum manifest, not a project workflow state file. If the project already has its own documents, the installer preserves them. See [installation](installation.md), [target layout](../reference/target-project-structure.md) and [host integration](../04-design/host-integration-design.md).
