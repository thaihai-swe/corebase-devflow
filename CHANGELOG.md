# Changelog

## 2.1.0

### Breaking & Highlights
- **Merged `devflow-product-init` into `devflow-product-discover` (15 skills total):** `devflow-product-discover` (`docs_only` profile, entry `corebase-devflow doctor`) now handles both workspace profiling/reconciliation (`docs/project/project-profile.md`) and evidence-backed product/codebase discovery (`docs/product/discovery.md`).
- **Generic `AGENTS.md` distribution:** `install.sh` now copies the kit's generic, project-agnostic root `AGENTS.md` verbatim into target projects (preserving any existing `AGENTS.md`). Removed `workspace-assets/agents-starter.md`; stack auto-detection writes into `docs/project/project-profile.md`, and DevFlow skill/CLI pointers live in `docs/README.md`.
- **Clean upgrade pruning:** `--upgrade` now prunes empty managed skill directories left behind when removed skills (such as `devflow-product-init`) are uninstalled.
- **Executable skill eval runner (`tools/run_skill_evals.py`):** Runs `evals/skills/*.json` in `--mode dry-run` (offline boundary/rubric validation) or `--mode live --runner claude|codex` (isolated temp-repo execution with deterministic managed-file, `tool_profile`, rubric, and approval-forgery checks), plus `--add-negative` to capture incident regressions directly into eval specs.
- **Incident-to-work seeding (`workflow init-work --from-incident`):** Seeds a redacted, digest-linked `NOT_APPROVED` draft `requirements.md` from a saved incident report without introducing a background telemetry daemon.

## 2.0.0

### Highlights
- **Pure standard-library Python 3.9+ runtime (`runtime/devflow_runtime/`):** Zero third-party dependencies, cross-platform POSIX (`corebase-devflow`) and Windows (`corebase-devflow.cmd`) launchers, and a clean public Python library API (`devflow_runtime.api`).
- **16 manually invoked engineering skills:** Lean `SKILL.md` (≤2 KB), `references/contract.json` (`tool_profile`, `entry_command`, `required_headings`), `references/procedure.md` (≤3 KB with merged acceptance checklists), standardized YAML-frontmatter templates, and 16 behavioral evaluation specs under `evals/skills/`.
- **4-verb progressive Context CLI (`get`, `assemble`, `handoff`, `metrics`):** Supports `--format slim --short-hash` plain-text transport, polyglot outlines and symbol lookup (Python AST, TypeScript/JavaScript, Go, Rust, Java), `--symbol --with-imports`, repeatable `--section path#Heading` and `--policy`, `--git-diff`, priority-ordered assembly, `closest_headings` hints, and precision secret redaction.
- **Canonical JSON task lifecycle (`implementation-tasks.json`):** Schema-validated task specs with strict field ownership, optimistic concurrency with conflict summaries, `task approve --actor --note [--pr-url|--git-ref]`, atomic `task check --run`, `task verify --from-report`, exact `stale_reasons` diagnostics, and a built-in pure-stdlib closed YAML reader.
- **Unified validation, workflow & quality tooling:** `corebase-devflow check` with 3-tier severities (`MUST_BLOCK`, `SHOULD_WARN`, `INFO`) and uniform exit codes (`0/1/2/3`), `workflow init-work`/`route`/`next`/`close-check`/`archive-check`/`set-omission`/`set-delta`/`delta-preview`, cross-work `depends_on_work` impact analysis, `quality init --stack`, and `doctor --fix-safe`.
- **Safe multi-host installer:** Supports Codex (`.agents/skills/`) and Claude Code (`.claude/skills/` with `disable-model-invocation: true` and `allowed-tools`), SHA-256 manifest protection, `--upgrade`, `.corebase-devflow/VERSION`, `.corebase-devflow/.gitignore` (`local.json`), custom `.corebase-devflow/paths.json`, and stack auto-detection.
- **Zero-dependency test & evaluation suite:** 7 test modules under `tests/` (unit, integration, contract/parity, security fuzzing), transport and host-install feature benchmarks (`tools/assess_quality.py`), and paired pilot comparator (`tools/evaluate_pilot.py`).
