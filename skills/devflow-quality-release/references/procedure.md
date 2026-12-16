# devflow-quality-release — engineering procedure

## Required context and entry

Use the skill entry once and `workflow close-check --work-id ID` (plus `workflow archive-check --work-id ID` when assessing archival). No milestone prerequisite applies.

## Work method

1. Freeze release candidate revision (flagging dirty-tree or unpinned-dependency risks), included independent work IDs, canonical verification reports, target environment, and delivery mode.
2. Aggregate current verification reports, quality gates (`quality evaluate`), and impact analysis (`impact analyze`); distinguish feature pass states from whole-system release readiness.
3. Review cross-work interaction risks (even when individual features passed), packaging integrity, compatibility, migrations, observability, rollback, and recovery readiness with source-backed evidence.
4. Check user-visible docs, known issues, required approvals, and living requirement delta reconciliation (`workflow delta-preview` / `archive-check`); retain `NOT_RUN` where evidence is absent and block archival on unreconciled deltas.
5. Only when release scope explicitly includes a named milestone closure assessment, evaluate its plan, work allocation, and integration gates and write separate `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md`; otherwise record `NOT_APPLICABLE`.
6. **Retro Capture:** Record 3 concise bullets: (a) root cause of any surprise/rework, (b) guardrail/test preventing recurrence, (c) pointer to update `docs/project/conventions.md` or `docs/project/memory/` via `devflow-system-knowledge` if warranted.
7. Produce an advisory `GO | NO-GO | CONDITIONAL` recommendation linked to evidence, residual risks, and authorized decision owner; leave sign-off `NOT_APPROVED` until granted.

For current layouts run `check --release FOLDER` for plans and rehearsal evidence. Only after external deployment, add `--post-release` and refer drift to the specification owner. Never infer sign-off.

## Decision rules and boundaries

- Read-only assessment: never deploy, publish, push, merge, close work, or substitute an advisory recommendation for authorized human sign-off. Do not auto-suggest `devflow-system-maintain`.

## Output and handoff

Populate `templates/release-readiness.md` at `artifacts/releases/{release-id-and-name}/release-readiness.md` (and `templates/milestone-verification.md` only for applicable milestone closure). Return the minimum portable handoff; suggest no automatic next skill.

## Acceptance checklist

- [ ] Included independent work IDs, candidate revision, target environment, and current verification reports cited.
- [ ] Cross-work integration, migration, rollback, and operational evidence assessed; unrun checks remain `NOT_RUN`.
- [ ] Milestone closure applicability recorded and kept separate from `release-readiness.md`.
- [ ] Advisory recommendation separated from authorized sign-off; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
