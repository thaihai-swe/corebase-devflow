# Getting started

CoreBase DevFlow installs 16 Markdown engineering skills and a zero-dependency local Python 3.9+ runtime. It does not install a model or autonomous agent runner—the coding host supplies the model, file tools, execution permissions, and conversation context.

## 1. Install in your project

From the kit directory, run:

```bash
bash install.sh --target /path/to/project --dry-run
bash install.sh --target /path/to/project
```

Defaults: `--host codex` (`.agents/skills/`), `--apply`, and starter scaffolding (`--init`). Use `--host claude` for Claude Code (`.claude/skills/`). Plain Python 3.9+ is required; no `pip` or virtual environment setup is needed. See [Installation](installation.md) for `--upgrade`, `--validate`, `--no-init`, and `--uninstall`.

## 2. Confirm host discovery

Confirm that your coding host lists the 16 installed `devflow-*` skills (`$devflow-*` in Codex or `/devflow-*` in Claude Code). Reload or configure the host if required. File installation alone does not prove host discovery.

## 3. Run one skill at a time

Start with a bounded read-only request. For example, invoke `$devflow-product-discover` (Codex) or `/devflow-product-discover` (Claude Code):

> Use `devflow-product-discover` on this repository. Inspect the relevant code, tests, and project documents. Report source paths, observed facts, unknowns, and blockers. Do not change files.

For standalone work, pick the shortest safe risk-based route with `./.corebase-devflow/bin/corebase-devflow workflow route --profile quick|standard|high-risk`:

- **Quick fix:** `specify` (with `workflow set-omission`) → `implement` → `verify`.
- **Standard feature:** `specify` → `design` → `tests` → `tasks` → `implement` → `verify`.
- **High-risk change:** Add `--risk security|sensitive-data|migration|public-interface|production` to escalate automatically and include `architecture-decision` and `quality-release`.

Every skill requires its own explicit user invocation. No roadmap or milestone is required for standalone work.

## 4. Verify with deterministic checks

From the adopter project root, run the local launcher:

```bash
./.corebase-devflow/bin/corebase-devflow doctor
./.corebase-devflow/bin/corebase-devflow check --work-id FEAT-001
./.corebase-devflow/bin/corebase-devflow lifecycle --file docs/product/product-definition.md
./.corebase-devflow/bin/corebase-devflow workflow next --work-id FEAT-001
```

- `doctor` checks installed manifest SHA-256 digests, kit version, and starter status (`--fix-safe` repairs disposable caches or `.gitignore`).
- `check --work-id` validates artifact structure, frontmatter, required headings, AC/test traceability, freshness, and evidence completeness (`exit 0` = structurally checked, `exit 3` = review required).
- Structural checks never execute your test suite or grant human approval.

See [practical examples](practical-examples.md) for complete end-to-end transcripts and [runtime interfaces](../reference/runtime-interface.md) for the full CLI reference.
