# devflow-planning-milestone — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-planning-milestone`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Resolve selected milestone ID, intended outcome, parent requirement references and recorded prerequisites; assess roadmap dependency readiness.
2. Partition capability into bounded development steps with stable IDs and explicit input/output boundaries; avoid overlapping ownership.
3. Define for each step its prerequisites, feature/requirement references, integration touch points and acceptance evidence.
4. Sort steps topologically and note parallelizable work only where integration contracts are stable.
5. Record shared infrastructure, compatibility, security and regression gates that must be checked at milestone integration time.
6. Preserve existing development-step paths and identities; reconcile updates instead of generating duplicate plans. Write one plan per step at `docs/05-delivery/development-steps/{milestone-name}/{development-step-name}.md`, or its established canonical path. Record its ID, bounded deliverable, inputs and outputs, prerequisites, requirement references, integration touch points and acceptance evidence. Do not duplicate the milestone requirements.
7. Publish the step matrix with each step-plan path, unresolved dependencies and manual handoff to `devflow-engineering-specify` for one selected step.

## Decision rules and boundaries

- Do not write per-feature implementation tasks or certify milestone completion.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/milestone-requirements.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Create or reconcile the separate step plans named in the matrix. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
