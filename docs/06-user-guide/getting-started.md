# Getting started

DevFlow installs Markdown skills. It does not install a Python engineering runtime. The host supplies the model, file access, command execution, and conversation context.

## 1. Install the skills

From the kit repository, run:

```bash
bash install.sh --target /path/to/project --dry-run
bash install.sh --target /path/to/project
```

Python 3.9 or later is required by the installer. Read [Installation](installation.md) before upgrading an existing installation. The installer blocks modified or unowned package files. It does not migrate old runtime files.

## 2. Confirm host discovery

The default installation path is `/path/to/project/.agents/skills/`. Host discovery varies. Confirm that the host lists the installed `devflow-` skills. Reload or configure the host as its documentation requires. File installation alone does not prove host discovery.

## 3. Run one skill at a time

Start with a bounded request. For example, explicitly invoke `$devflow-product-discover` in Codex or `/devflow-product-discover` in Claude Code with these instructions:

> Use `devflow-product-discover` on this repository. Inspect the relevant code, tests, and project documents. Report source paths, observed facts, unknowns, and blockers. Do not change files.

Review the report and its sources before you continue. For a feature, use the relevant skills in this order:

`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.

You may start at any skill whose prerequisites exist. Use `shared/workflow-and-handoffs.md` and `shared/artifact-contracts.md` to guide handoffs and artifact locations. Existing project conventions take priority over suggested paths.

## 4. Verify actual evidence

The skills do not run automatically and do not enforce acceptance. The host must run requested commands with appropriate permission. Record the actual command, environment, revision or files, result, and evidence location. Keep planned checks separate from executed checks. Use project CI and an authorized reviewer for approval.

See [Current workflows and handoffs](../05-workflows/workflow-overview.md) for new-project, existing-project, feature, and release paths.

## 5. Optional structural checks and manual qualification

From an installed Codex project, use `./.corebase-devflow/bin/corebase-devflow validate artifacts --work-id FEAT-001` to flag missing generated artifacts, unresolved metadata, links and AC mappings. This read-only utility is installed under `.corebase-devflow/` and cannot execute tests or approve a gate. The [acceptance criteria](../02-requirements/acceptance-criteria.md) distinguish offline structural checks from externally observed host outcomes.

The optional `corebase-devflow doctor` command checks installed manifest digests and starter document status without writing files. `corebase-devflow assurance lifecycle`, `consistency`, `metrics`, and `evaluate` provide further read-only checks; all skill invocation remains manual.

Retrospective feedback may be written within the current work record or a user-selected JSON record, then checked with `corebase-devflow assurance feedback --record FILE`. The check is read-only and does not automatically update a skill.
