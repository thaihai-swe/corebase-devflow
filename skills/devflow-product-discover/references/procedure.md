# devflow-product-discover — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-product-discover`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Frame explicit discovery questions, stakeholders and boundaries; identify what would count as evidence rather than treating hypotheses as findings.
2. Inventory the smallest applicable documents, source files, observed behaviors, usage data and user-provided statements; record origin and revision of each.
3. Use bounded source inspection and relevant commands only with host permission; distinguish current behavior from intended requirements.
4. Create a finding ledger with confidence and evidence type; contrast stakeholder claims, code observations and gaps instead of collapsing disagreement.
5. Identify user problems, constraints, possible opportunities and unresolved questions. Mark speculative explanations as hypotheses.
6. Prioritize unanswered questions by impact and what evidence could settle them; avoid recommending a solution with unsupported feasibility claims.
7. Produce a discovery report and a decision-ready handoff, not a PRD or approved architectural decision.

## Documentation ownership and applicability

Treat starter status and repository observations separately. Record source-backed facts and unknowns in the discovery report; reference the project profile and canonical documents without replacing them or turning observations into approved requirements.

## Decision rules and boundaries

- Do not approve product strategy, change implementation, or manufacture stakeholder research.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/discovery-report.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
