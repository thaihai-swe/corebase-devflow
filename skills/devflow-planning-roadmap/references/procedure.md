# devflow-planning-roadmap — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-planning-roadmap`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Establish product outcomes, capability groups, non-goals, NFR/security drivers, available capacity and release constraints.
2. Form milestones as independently demonstrable outcomes, not lists of implementation tasks. Preserve existing milestone IDs and naming conventions.
3. Build a dependency map of required prior capabilities, architectural enablers and external approvals. Detect cycles and missing inputs.
4. Sequence milestones by dependency, risk retirement, customer value and integration order; explicitly expose optional/candidate work.
5. For each milestone define entry conditions, owned scope, measurable integration exit criteria, evidence and known decision gates.
6. Identify critical path, external blockers and re-planning triggers; do not convert rough estimates into promises.
7. Publish a roadmap table and dependency narrative, with a manual handoff to milestone planning for the selected milestone.

- Reconcile the preinitialized milestone-roadmap starter without overwriting its project-owned content. Document the real stage and do not set ACCEPTED from script output.

## Documentation ownership and applicability

Maintain the optional project delivery roadmap. Its precreated template does not require milestone planning. Reference independent work and milestone plans; leave detailed allocation, execution state and verification evidence in their existing artifacts/.

## Decision rules and boundaries

- Do not require a roadmap for a standalone feature or claim milestone acceptance without evidence.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/roadmap.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
