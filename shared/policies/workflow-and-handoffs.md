# One-skill manual invocation and portable handoffs

Every CoreBase DevFlow skill is invoked explicitly and independently by the user (`$devflow-*` in Codex, `/devflow-*` in Claude Code). A broad end-to-end prompt never authorizes chaining skills automatically.

## Per-skill operating contract

1. Read `SKILL.md`, `references/contract.json`, and `shared/policies/core-protocol.md`.
2. Resolve required and applicable conditional inputs; stop and report `BLOCKED` if mandatory authority is missing or stale.
3. Write only contract-owned outputs. Never modify another skill's artifact or infer human approval.
4. Emit a compact portable handoff and recommend—never invoke—the next manual skill.

## Minimum portable handoff fields

Every invocation records these eight fields once (inline or via `context handoff --create --validate`):
- `work_id`, `producing_skill`, `artifact_path`, `sources` (path, authority, digest or `UNKNOWN`, state), `output_status` (`DONE_WITH_EVIDENCE | PARTIAL | BLOCKED`), `evidence_status`, `blockers`, and `suggested_next_manual_skill`.

## Scope-adaptive working paths

Use `corebase-devflow workflow route --profile quick|standard|high-risk|full [--risk ...]` to pick the shortest safe route and inspect cost/turn estimates:
- **Quick:** `specify` (with stage omissions) → `implement` → `verify`.
- **Standard:** `specify` → `design` → `tests` → `tasks` → `implement` → `verify`.
- **High-risk / Full:** adds `architecture-design`/`architecture-decision` and `quality-release` (automatically escalated when `--risk security|sensitive-data|migration|public-interface|production` is declared).

No profile waives acceptance coverage, observed test evidence, or human approval gates.

## Cross-skill context reuse boundary

- Run `corebase-devflow context handoff --create --validate --work-id ID --skill SKILL` after writing an artifact to emit a derived receipt in `.corebase-devflow/cache/handoffs/` (including `payload_stats`).
- Use `context handoff --compact-summary --work-id ID --skill SKILL` to emit a ≤200-token summary for chat handoff, or `--embed --artifact PATH` to update the fenced `devflow-context-json` block in the artifact.
- Run `corebase-devflow context assemble --work-id ID --skill NEXT_SKILL --format slim` in the next invocation. Assembly re-verifies every live file SHA-256 digest before reuse, auto-binds `implemented_change` and `actual_execution_evidence` for `devflow-quality-verify`, and never imports prior skill instructions.
- Use `corebase-devflow workflow next --work-id ID` to inspect current artifact completeness and the deterministic next recommended manual skill.
