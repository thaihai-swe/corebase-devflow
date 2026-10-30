# devflow-product-define — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-product-define`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Translate explicit product intent and verified discovery findings into problem statement, target users, value proposition and measurable goals.
2. Separate in-scope capabilities, non-goals, assumptions and externally imposed constraints; resolve conflicts with existing approved product sources.
3. Define user journeys and capability boundaries without prematurely prescribing architecture or internal algorithms.
4. Assign or preserve stable requirement IDs. For each functional requirement state observable behavior, priority, actor, trigger and acceptance method.
5. For each non-functional requirement specify operating conditions, metric, threshold where known, and a feasible measurement procedure; mark undecided targets as TBD.
6. Map each capability to requirements and identify dependencies, risks, compliance concerns and decisions awaiting an authorized owner.
7. Record how the product definition relates to the canonical software-requirements baseline without creating a conflicting second SRS. Provide a manual architecture/planning handoff.

- When an initialized product-definition or requirements starter exists, preserve user edits and advance from NOT_STARTED only after drafting real content. Use `corebase-devflow assurance lifecycle --file docs/01-product/product-definition.md` for a read-only state check; an ACCEPTED state needs a recorded authorized review, not a tool-generated approval.

## Decision rules and boundaries

- Do not decompose a single feature into implementation tasks or approve product scope on behalf of the user.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/product-requirements.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
