# One-skill manual invocation and portable handoffs

Every CoreBase DevFlow skill is invoked explicitly and independently by the user (`$devflow-*` in Codex, `/devflow-*` in Claude Code). A broad end-to-end prompt never authorizes chaining skills automatically.

## Per-skill operating contract

1. Read `SKILL.md` and `shared/policies/core-protocol.md`, and run the skill's `entry_command` (`context assemble --format slim`) instead of reading raw `contract.json`.
2. Resolve required and applicable conditional inputs; stop and report `BLOCKED` if mandatory authority is missing or stale.
3. Write only contract-owned outputs. Never modify another skill's artifact or infer human approval.
4. Emit a compact portable handoff and recommend—never invoke—the next manual skill.

## Minimum portable handoff fields

Merge these eight fields into the final reply once. Use a resolvable reference for a detailed source list in the same repository; otherwise expand it. Do not repeat YAML headers or machine receipts:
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

- For work outputs where instructed, use `corebase-devflow context handoff --create --validate --format slim --work-id ID --skill SKILL`. For blocked work without an output or implementation without a ledger, hand off inline instead. Add `--source-plan FILE` when an existing matching plan is available; never fabricate one. The replaceable cache records observed files only, not validation findings, authority, completion or approval. Resolve missing inputs and validation blockers separately.
- `context handoff --resume --record FILE --work-id ID --skill PRODUCER --format slim` checks recorded references only. Unchanged bytes are not delivery. For recovery prefer `workflow resume`; for orientation use `context handoff --compact-summary --work-id ID` (1,200 characters, not tokens). Review omitted details before proceeding. `--embed PATH --work-id ID --record FILE` is for validated context records only, never embed a self-hashing receipt.
- Run `corebase-devflow context assemble --work-id ID --skill NEXT_SKILL --format slim` in the next invocation. Assembly re-verifies every live file SHA-256 digest before reuse, auto-binds `implemented_change` and `actual_execution_evidence` for `devflow-quality-verify`, and never imports prior skill instructions.
- Use `corebase-devflow workflow next --work-id ID` to inspect current artifact completeness and the deterministic next recommended manual skill.
