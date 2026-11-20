# devflow-planning-milestone — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-planning-milestone` for a selected milestone. Milestone planning is optional for work development. Read `references/contract.json`; resolve the milestone outcome, applicable roadmap/requirements and actual prerequisite evidence. Reconcile existing IDs and paths without silent migration or transferred approval.

## Work method

1. Identify the milestone's measurable integrated outcome, scope, dependencies, exit gates and applicable parent requirement references.
2. Inspect existing independent work requirements and verification state. Preserve work IDs and canonical paths; work is not nested under or renumbered for a milestone.
3. Create or reconcile `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` using `templates/milestone-plan.md`. Reference existing work IDs and canonical `artifacts/{work-id-and-name}/requirements.md` paths, dependencies, allocation status and integration evidence needed.
4. If work does not exist yet, propose its allocation and bounded objective in the plan. Clearly mark it PROPOSED and its requirements NOT_CREATED. A proposed ID/path is not a created work item, approved scope or reservation. Recommend an explicit engineering-specify invocation to establish its requirements.
5. When a separate requirement allocation is useful, create or reconcile the optional local `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md` using its template. Otherwise retain the allocation table in the plan and record that the separate output is not applicable. Keep parent requirement texts in their authoritative source; never put milestone allocations in `docs/`.
6. Check reference uniqueness, allocation completeness, readiness state and cross-work integration gates. Identify unresolved work-scope conflicts for the requirements owner; do not alter work requirements.
7. Record provenance, proposed versus accepted allocation, blockers and actual evidence. Provide a compact handoff for a separate user-selected skill.

Apply the shared rules in `.corebase-devflow/shared/context-selection.md` to the selected scope. Resolve partial retrieval and freshness blockers before completion claims.

## Documentation ownership and applicability

Use the roadmap only when it contains applicable planning decisions. An unused roadmap starter is not a required plan. Keep milestone allocations under artifacts/milestones/ and reference canonical work requirements without copying them into docs/.

## Decision rules and boundaries

- This skill owns only the milestone plan and optional local allocation record. It MUST NOT create or own work `requirements.md`, behavioral sections, work directories with placeholder requirements, implementation tasks or test evidence.
- Milestone grouping does not require one accountable milestone per work item. Reference canonical work once; do not copy requirements into each milestone.
- Preserve existing canonical paths, IDs and legacy records until migration is explicitly authorized.
- Do not run tests, close a milestone, infer approval or invoke another skill automatically.

## Output and handoff

Use `templates/milestone-plan.md` and, only when applicable, `templates/milestone-requirements.md`. Report milestone ID, allocated work IDs/paths, proposed work, output applicability, source revisions, actual checks and blockers. Suggest `devflow-engineering-specify` only when work requirements need a separate explicit invocation.
