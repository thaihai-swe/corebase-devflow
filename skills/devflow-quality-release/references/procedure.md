# devflow-quality-release — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-quality-release`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

Start with the explicit release scope, independent work IDs and canonical verification reports. A milestone is not required. Create release readiness at `artifacts/releases/{release-id-and-name}/release-readiness.md`. Only when the selected scope includes a named milestone closure assessment, resolve its plan, complete work allocation and integration exit gates; create or update the separate `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` evidence record when its sources are available. Missing closure sources block closure, not unrelated release scope. Record output applicability. Neither a work PASS nor a release recommendation closes a milestone or grants approval.


1. Identify release candidate, included work IDs, evaluated revision, target environment and intended delivery mode.
2. Aggregate current verification reports and unresolved risk/acceptance gaps; distinguish feature pass states from whole-system release readiness.
3. Review packaging integrity, compatibility matrix, migrations, observability, operational rollback and recovery readiness with actual source evidence.
4. Check documentation and user-visible behavior changes, known issues and required approvals; mark checks NOT_RUN when evidence is absent.
5. Evaluate regression/integration coverage across components and make explicit release blockers and conditions rather than relying solely on individual feature reports.
6. Produce an advisory GO / NO-GO / CONDITIONAL recommendation, each linked to evidence, residual risks and authorized decision owner.
7. Record sign-off separately when actually granted; end with release-readiness report and no automatic handoff to unrelated kit maintenance.

## Decision rules and boundaries

- Do not deploy, publish, automatically run a release, or substitute for authorized sign-off.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/release-readiness.md` at the contract's primary output path unless the project has an established canonical destination. Use `templates/milestone-verification.md` only for the separate applicable milestone closure evidence/update; do not substitute it for the release-readiness report. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
