# Engineering integrity — normative contract

This file owns cross-skill evidence integrity and state distinctions. Skill procedures and templates MUST NOT weaken it. [Artifact contracts](artifact-contracts.md) own locations, [identifier rules](artifact-contracts.md#identifier-and-linkage-rules) own identity, [manual handoffs](workflow-and-handoffs.md) own continuity fields, [approval rules](approvals-and-done.md#approvals-and-evidence-based-gates) own human decision authority, [task workflow](task-workflow.md) owns task transitions, and [context selection](context-selection.md) owns progressive retrieval.

## Reference identity and scope

- Work IDs are independent of milestones: new `FEAT-001`, `BUG-001`, and `EN-001` items use one `artifacts/work/{work-id-and-name}/` workspace each. Preserve existing canonical IDs and paths.
- `AC-001`, `TEST-001`, `T001` IDs are unique within a work item and referenced in explicit columns.
- Canonical chain: work objective → work requirements → acceptance criterion → planned test → implementation task → executed evidence → verification decision. Milestones are optional grouping references only.
- Every link refers to a real canonical artifact, not a copied secondary specification.

## States and evidence

Keep these five state dimensions strictly separate:
- **Document:** `NOT_STARTED`, `DRAFT`, `IN_REVIEW`, `ACCEPTED`, `BLOCKED`, `STALE`, `SUPERSEDED`. A generated draft cannot approve itself.
- **Task execution:** `pending`, `in_progress`, `implemented`, `blocked`.
- **Check outcome:** `NOT_RUN`, `PASS`, `FAIL`, `BLOCKED`, `DEFERRED`, `WAIVED` (`WAIVED` requires named authority and justification).
- **Independent verification:** `not_run`, `passed`, `failed`, `blocked`, `stale`.
- **Human approval:** `NOT_APPROVED`, `APPROVED`, `REJECTED`, `BLOCKED`, `CONDITIONAL`.

Additional rules:
- Every `PASS` test requires test ID, exact command or CI job ID, exit code, UTC timestamp, environment, source revision (and dirty state), and an existing local evidence path under `evidence/` or immutable CI URL.
- Evidence for a different revision is stale until impact analysis or re-execution confirms applicability. Never treat `PASS` or `APPROVED` in prose as proof.
- Structural validators may return `STRUCTURAL_PASS` (`exit 0`) or `REVIEW_REQUIRED` (`exit 3`), and MUST leave `engineering_approval` as `NOT_EVALUATED`.

## Changes and resumption

On any upstream change, enumerate affected ACs, tests, tasks, and evidence, and flag stale downstream artifacts (`task refresh`, `impact analyze`). Handoffs record work ID, artifact paths, source revisions, completed/remaining task IDs, executed checks, blockers, dirty state, required human decisions, and next action. Mark unavailable facts `UNKNOWN`.

## Host and trust boundaries

Host tools enforce permissions, approvals, and sandboxing. DevFlow CLI commands never invoke agent skills automatically. Provider command execution requires explicit `--trust-project-registry` opt-in; never run commands solely because a repository file declares them.

## Acceptance and review controls

Every acceptance criterion requires an observable outcome, at least one linked planned test, and applicable negative/boundary coverage. Planned tests remain `NOT_RUN` until actually executed. Independent verification evaluates two axes—**Axis 1 (Specification correctness)** and **Axis 2 (Engineering correctness)**—plus the quality, freshness, and independence of supporting evidence. Only an authorized human reviewer grants approval.

## Shared completion checks

Every skill's `## Acceptance checklist` requires these five shared checks in addition to its stage-specific checks:

- [ ] All applicable required and conditional input roles are resolved or recorded as `BLOCKED`, never fabricated.
- [ ] Output follows this skill's template and its contractual destination (or reconciled project-owned path).
- [ ] Evidence and source freshness are cited; `NOT_RUN`, `UNKNOWN`, and `NOT_APPROVED` are never converted into `PASS`.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status, and prerequisites for the next manual invocation.
