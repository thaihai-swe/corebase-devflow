# One-skill manual invocation and portable handoffs

Every CoreBase DevFlow skill is invoked explicitly and independently by the user (`$devflow-*` in Codex, `/devflow-*` in Claude Code). A broad end-to-end prompt never authorizes chaining skills automatically.

## Per-skill operating contract

1. Read `SKILL.md` and `shared/policies/core-protocol.md`, and run the skill's `entry_command` (`context assemble --format slim`) instead of reading raw `contract.json`.
2. Resolve required and applicable conditional inputs; stop and report `BLOCKED` if mandatory authority is missing or stale.
3. Write only contract-owned outputs. Never modify another skill's artifact or infer human approval.
4. Emit a compact portable handoff and recommend—never invoke—the next manual skill.

## Minimum portable handoff fields

Every invocation records these eight fields once (inline or via `context handoff --create --validate`):
- `work_id`, `producing_skill`, `artifact_path`, `sources` (path, authority, digest or `UNKNOWN`, state), `output_status` (`DONE_WITH_EVIDENCE | PARTIAL | BLOCKED`), `evidence_status`, `blockers`, and `suggested_next_manual_skill`.

## Scope-adaptive working paths

Use `corebase-devflow workflow route --profile debug|quick|standard|high-risk|full [--risk ...]` to see the recommended manual route:
- **Debug:** investigate before specifying. Declared risks retain investigation and add design, tests, and tasks.
- **Quick:** `specify` (with stage omissions) → `implement` → `verify`.
- **Standard:** `specify` → `design` → `tests` → `tasks` → `implement` → `verify`.
- **High-risk:** adds independent security or engineering review and owner authorization. Use the conditional safeguards when an architecture decision is unresolved or an intended release requires assessment.
- **Full:** includes system architecture and release assessment. Optional decisions and milestones remain separate.

No profile waives acceptance coverage, observed test evidence, or human approval gates.

## Cross-skill context reuse boundary

- Run `corebase-devflow context handoff --create --validate --work-id ID --skill SKILL` after writing an artifact to emit a derived receipt in `.corebase-devflow/cache/handoffs/` (including `payload_stats`).
- Use `context handoff --compact-summary --work-id ID --skill SKILL` to emit a ≤300-token summary for chat handoff, or `--embed PATH --work-id ID --record FILE` to update the fenced `devflow-context-json` block in the artifact.
- Run `corebase-devflow context assemble --work-id ID --skill NEXT_SKILL --format slim` in the next invocation. Assembly re-verifies every live file SHA-256 digest before reuse, auto-binds `implemented_change` and `actual_execution_evidence` for `devflow-quality-verify`, and never imports prior skill instructions.
- Use `corebase-devflow workflow next --work-id ID` to inspect current artifact completeness and the deterministic next recommended manual skill.
