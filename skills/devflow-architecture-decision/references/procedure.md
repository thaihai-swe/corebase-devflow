# devflow-architecture-decision — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-architecture-decision`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. State one decision question and its scope, affected requirements, previous decisions and authorized decision maker.
2. Collect drivers, constraints and dated evidence; identify whether this is a new ADR, amendment or supersession.
3. Evaluate at least two feasible alternatives including the status quo where meaningful. Use consistent criteria such as security, complexity, reliability, portability and migration cost.
4. Recommend an option with explicit rationale and conditions; document rejected alternatives without straw-man comparisons.
5. Describe positive/negative consequences, reversibility, affected interfaces, migration and downstream artifacts needing review.
6. Leave status PROPOSED or IN_REVIEW until an actual authorized decision is recorded. On replacement, link the superseded ADR and preserve its history.
7. Create a reviewable ADR with evidence sources, decision owner and next manually invoked design activity.

## Decision rules and boundaries

- Do not silently rewrite accepted ADR history or treat a recommendation as authorized approval.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/architecture-decision.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
