# devflow-quality-release — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-quality-release`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

Start with the explicit release scope, independent work IDs and canonical verification reports. A milestone is not required. Create release readiness at `artifacts/releases/{release-id-and-name}/release-readiness.md`. Only when the selected scope includes a named milestone closure assessment, resolve its plan, complete work allocation and integration exit gates; create or update the separate `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` evidence record when its sources are available. Missing closure sources block closure, not unrelated release scope. Record output applicability. Neither a work PASS nor a release recommendation closes a milestone or grants approval.


1. Identify release candidate, included work IDs, evaluated revision, target environment and intended delivery mode.
2. Aggregate current verification reports and unresolved risk/acceptance gaps; distinguish feature pass states from whole-system release readiness.
3. Review packaging integrity, compatibility matrix, migrations, observability, operational rollback and recovery readiness with actual source evidence.
4. Check documentation and user-visible behavior changes, known issues and required approvals; mark checks NOT_RUN when evidence is absent.
5. Evaluate regression/integration coverage across components and make explicit release blockers and conditions rather than relying solely on individual feature reports.
6. Produce an advisory GO / NO-GO / CONDITIONAL recommendation, each linked to evidence, residual risks and authorized decision owner.
7. Record sign-off separately when actually granted; end with release-readiness report and no automatic handoff to unrelated kit maintenance.

If project quality gates are configured, inspect their applicable results using `quality evaluate`; missing or stale required evidence blocks a supported PASS. Gate execution needs explicit host authorization and the existing task authorization receipt. Use read-only `impact analyze` when changed sources require dependency review. Findings do not authorize scope changes or another skill. See `.corebase-devflow/shared/quality-gates.md` and `.corebase-devflow/shared/change-impact-rules.md`.

## Documentation ownership and applicability

Review applicable project documentation and delivered work reports by reference. A roadmap or SRS starter is not evidence of scope approval or completion. Keep readiness advice and milestone closure evidence in their separate canonical artifacts/.

## Decision rules and boundaries

- Do not deploy, publish, automatically run a release, or substitute for authorized sign-off.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/release-readiness.md` at the contract's primary output path unless the project has an established canonical destination. Use `templates/milestone-verification.md` only for the separate applicable milestone closure evidence/update; do not substitute it for the release-readiness report. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
