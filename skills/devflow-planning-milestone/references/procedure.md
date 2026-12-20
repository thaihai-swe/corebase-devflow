# devflow-planning-milestone — engineering procedure

## Required context and entry

Milestone planning is optional for standalone work. Resolve the selected milestone from project authority. Read the roadmap only when a formal one exists and readiness evidence for continuing milestones. Block on unresolved applicable inputs; the index is navigation only.

## Work method

1. Define the milestone's measurable integrated outcome, scope, dependencies, exit gates, and parent requirement references.
2. Inspect existing independent work items and verification state; preserve existing work IDs and canonical `artifacts/work/{work-id-and-name}/requirements.md` paths (never nest or renumber work under a milestone).
3. Create or update `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` referencing allocated work IDs, paths, dependencies, and cross-work integration gates.
4. For work not yet specified, propose its allocation marked `PROPOSED` with requirements `NOT_CREATED` (not approved scope or ID reservation).
5. Only when a separate local requirement allocation table adds value, write `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md`; otherwise record `NOT_APPLICABLE` in the plan. Never place milestone allocations in `docs/`.
6. Check allocation completeness, readiness evidence, and conflicts; report work-scope conflicts to the requirements owner without editing work artifacts.

## Decision rules and boundaries

- Owns only `milestone-plan.md` and optional local `milestone-requirements.md`. MUST NOT author work `requirements.md`, placeholder work folders, tasks, or test evidence, nor close a milestone or infer approval.
- Challenge untestable integration gates ("works end-to-end" without observable criteria) before finalizing the plan.

## Output and handoff

Populate `templates/milestone-plan.md` (and `templates/milestone-requirements.md` only when applicable). Handoff: scope and exit criteria.

## Acceptance checklist

- [ ] Selected milestone, sources, and readiness evidence recorded with revisions.
- [ ] Independent work IDs and canonical paths preserved; proposed work marked `PROPOSED` / `NOT_CREATED`.
- [ ] Optional `milestone-requirements.md` applicability recorded and kept under `artifacts/milestones/`.
- [ ] Cross-work integration gates and expected evidence explicit; no fabricated tests or approvals; apply shared completion checks.
