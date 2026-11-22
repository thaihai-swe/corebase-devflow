# devflow-engineering-specify — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-engineering-specify` with a bounded work objective or selected existing work requirements. This skill can create standalone work; no milestone, roadmap or pre-existing work file is required. Read `references/contract.json`. Resolve applicable governing project requirements and existing behavior for modifications. Record conditional applicability; absent inapplicable project requirements are not a blocker. Missing applicable authority or conflicting mandatory sources are blockers, not permission to invent them.

## Work method

1. Inspect existing artifacts and IDs. Preserve an existing work ID and canonical path. For new work, allocate an unused project-wide `FEAT-001`, `BUG-001` or `EN-001` ID and a descriptive slug under `artifacts/{work-id-and-name}/`.
2. Create or update the single canonical `requirements.md` using `templates/requirements.md`. Own work identity, objective, scope, exclusions, dependencies, FR/NFRs and acceptance criteria. A milestone allocation is an optional reference, not the authority for work requirements.
3. Record the explicit user objective and governing requirement paths/revisions when applicable. Link parent REQ/MR IDs without duplicating their canonical text. State why parent requirements or milestone allocation are not applicable for standalone work.
4. Develop observable scenarios, data/interface contracts, edge and negative behavior, compatibility, security and measurable acceptance criteria. For technical work, specify measurable outcomes and explain genuinely inapplicable behavioral areas.
5. Check observed existing behavior and applicable architecture; record change deltas, affected interfaces/tests, unknowns and source revisions. Keep proposed behavior separate from observed facts.
6. Check AC uniqueness, testability and boundary/negative coverage. Identify unsupported assumptions and approval decisions without inventing tests or approvals.
7. If requirements conflict with an existing milestone plan, report the impacted allocation for its owner to reconcile. Do not edit the milestone plan or other skills' artifacts. Record status and a portable manual handoff.

Apply the shared rules in `.corebase-devflow/shared/context-selection.md` to the selected scope. Resolve partial retrieval and freshness blockers before completion claims.

## Documentation ownership and applicability

Distinguish an applicable project-wide SRS from an unfilled starter. Reference governing product requirement IDs and relevant architecture decisions without duplicating their full text. This skill owns work requirements under artifacts/, not the project baseline or product definition.

## Decision rules and boundaries

- This skill is the sole owner of work requirements. Milestone planning may propose allocation but must not create or own these requirements.
- Do not prescribe implementation detail, silently migrate legacy feature files, infer approval, or create downstream placeholder artifacts.
- Do not invoke subsequent skills. Recommend a separate user invocation for design/testing.

## Output and handoff

Produce `artifacts/{work-id-and-name}/requirements.md`, or update the established reconciled canonical equivalent. Report work ID, exact path, changed requirements/ACs, source provenance, conditional applicability, blockers and approval/evidence state. Suggest `devflow-engineering-design` or `devflow-engineering-tests` for a later explicit invocation.

### Engineering handoff and reuse

Follow the **Engineering handoff and context assembly** section of `.corebase-devflow/shared/workflow-and-handoffs.md` for this selected skill. Use the actual work ID and current skill name; do not load prior skill instructions.

For changes to the governing SRS, use the optional inline living requirement delta in the existing brownfield section (shared artifact contract). Compute the actual base digest and use `workflow delta-preview`; review affected and unknown dependencies. Do not edit the current SRS in this work-specification skill. Custom formats use the existing manual impact/reconciliation procedure.
