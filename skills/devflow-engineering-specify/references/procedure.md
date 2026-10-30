# devflow-engineering-specify — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-engineering-specify`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Identify selected feature/step, authorized requested behavior, governing scope and existing requirement IDs; distinguish new feature from change delta.
2. State actors, triggers, normal path, alternate paths, failure paths and exclusions using observable language.
3. For each requirement provide stable ID, priority, preconditions, inputs, expected result and verifiable acceptance criteria.
4. Define boundary conditions, errors, security/privacy requirements, compatibility invariants and regression expectations.
5. For brownfield changes, separately record ADDED, MODIFIED, REMOVED or UNCHANGED behavior and identify prior/source requirement to reconcile.
6. Check for missing information or conflicting authority; block disputed acceptance criteria rather than invent decisions.
7. Produce a focused specification with a clear manual handoff to design or test specification, as appropriate.

- When requirements change, compare actual acceptance IDs against downstream design and test references for the same work ID; `corebase-devflow assurance consistency --work-id WORK_ID` identifies structural gaps but cannot prove semantic equivalence.

## Decision rules and boundaries

- Do not prescribe implementation details or invent a missing product approval.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/feature-specification.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
