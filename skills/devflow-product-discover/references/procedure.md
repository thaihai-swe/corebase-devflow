# devflow-product-discover — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-product-discover`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Frame explicit discovery questions, stakeholders and boundaries; identify what would count as evidence rather than treating hypotheses as findings.
2. Inventory the smallest applicable documents, source files, observed behaviors, usage data and user-provided statements; record origin and revision of each.
3. Use bounded source inspection and relevant commands only with host permission; distinguish current behavior from intended requirements.
4. Create a finding ledger with confidence and evidence type; contrast stakeholder claims, code observations and gaps instead of collapsing disagreement.
5. Identify user problems, constraints, possible opportunities and unresolved questions. Mark speculative explanations as hypotheses.
6. Prioritize unanswered questions by impact and what evidence could settle them; avoid recommending a solution with unsupported feasibility claims.
7. Produce a discovery report and a decision-ready handoff, not a PRD or approved architectural decision.

## Decision rules and boundaries

- Do not approve product strategy, change implementation, or manufacture stakeholder research.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/discovery-report.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
