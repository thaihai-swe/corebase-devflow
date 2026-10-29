# CoreBase DevFlow

Engineering skills for AI coding hosts. Use 16 focused skills to move from an idea or change request to requirements, design, implementation, and verification.

DevFlow provides Markdown instructions, procedures, checklists, and templates. Your host supplies the model, file tools, command execution, and conversation context. DevFlow installs no Python runtime, task database, context compiler, or acceptance gate.

## Install into a project

```bash
bash /absolute/path/to/devflow/install.sh --target /path/to/project
```

Python 3.9+ is required to run the installer and the optional provider utility. Maintainer checks also use Python. Installed Markdown skills do not require Python. Nothing is downloaded automatically. The default host directory is `.agents`; use `--host .claude` or another dedicated relative directory if needed. Host skill discovery must be verified in your host.

```bash
bash /absolute/path/to/devflow/install.sh --target /path/to/project --dry-run
bash /absolute/path/to/devflow/install.sh --target /path/to/project --no-init
bash /absolute/path/to/devflow/install.sh --target /path/to/project --validate
bash /absolute/path/to/devflow/install.sh --target /path/to/project --uninstall
```

The installer copies `skills/` and `shared/` into the host directory. By default it also creates the full `docs/00-project/` through `docs/07-release-operations/` directory layout, `artifacts/`, missing project foundations, a memory index, and product-document scaffolding. See the [complete target structure](<engineer-docs/workflows/Expected Target Repository Structure.md>). Existing project documents are preserved. A checksummed `<host>/.devflow-skills.json` tracks installed package files, not engineering work. Modified or unowned package paths block installation and uninstall. Uninstall preserves project documents and leaves upgrade backups under `<host>/.devflow-install-backups/`. Keep or remove those backups after review.

A legacy `.devflow/devflow-installations.json` does not block installation. The installer does not read, migrate, or remove it. Existing package files without a current ownership manifest still block installation to prevent overwrites.

## Choose a workflow

- **New project:** product-init → product-discover → product-define → architecture-design → planning-roadmap.
- **Existing application:** product-discover → engineering-specify → engineering-design → engineering-tests → development-tasks → development-implement → quality-verify.
- **Known feature:** engineering-specify → engineering-design → engineering-tests → development-tasks → development-implement → quality-verify.
- **Release assessment:** quality-verify → quality-release.

Use the full `devflow-` skill name in your host's skill picker. Slash-command support varies by host. Review each output before continuing; no scheduler invokes the next skill.

Example request for `devflow-product-init`:

> Inspect this repository for a personal task tracker. Identify starter documents, known facts, and missing decisions. Create a draft project profile. Do not choose a stack or write application code.

## Optional third-party integrations

The kit retains OpenCodeReview, GitNexus, CodebaseMemoryMCP, and Ruff in `shared/tool-providers-registry.json`. Project selection remains in `docs/00-project/tool-providers.md`. Use host-native integration or the standalone kit utility:

```bash
python3 /path/to/devflow/tools/providers.py list --root /path/to/project
python3 /path/to/devflow/tools/providers.py check --root /path/to/project --provider open-code-review
```

The utility can run a selected registry action with `run --provider NAME --action NAME`. Review commands and obtain host permission first. It installs nothing, does not sandbox commands, and records no harness state. Executable availability does not establish current provider compatibility.

See [current product specification](engineer-docs/product/product-overview.md), [architecture](engineer-docs/architecture/architecture-overview.md), and [real-host pilot protocol](engineer-docs/quality/host-and-pilot-validation.md).

## Boundaries

Skills guide the agent; they do not enforce compliance, authenticate reviewers, or sandbox commands. Use your existing Git, CI, and human review process. Reports must distinguish PASS, FAIL, BLOCKED, and NOT_RUN. A generated document is not an approval or evidence of execution.

## Maintainer checks

```bash
python3 -m unittest discover -s tests -v
python3 tools/check_contracts.py
python3 tools/validate_artifacts.py --root /path/to/project --work-id FEAT-001
python3 tools/build_release.py --output /tmp/corebase-devflow.zip
```

## Layout

- `skills/`: 16 skill entry files, procedures, checklists, and templates.
- `shared/`: artifact, evidence, traceability, and handoff conventions.
- `workspace-assets/`: optional project-owned starter documents.
- `tools/`: installation and package checks; not copied into adopter projects.
- `engineer-docs/`: [maintainer documentation](engineer-docs/README.md).
- `tests/`: installer, validator, packaging and contract regression tests.
- `engineer-docs/architecture/diagrams/`: current self-contained Mermaid diagrams.

## Engineering assurance

The normative [engineering integrity contract](shared/engineering-integrity.md) defines evidence, references and resumption. The [validation and real-host pilot plan](engineer-docs/quality/validation-and-pilot-plan.md) lists outstanding real-host gates. Package checks do not imply engineering approval.
