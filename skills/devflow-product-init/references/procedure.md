# devflow-product-init — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-product-init`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Locate the project root and classify it as greenfield, brownfield or partly initialized from observable files; do not infer intent from an empty directory.
2. Inventory existing docs, code, test entry points, host skill installations, and the central `.corebase-devflow/` launcher. Distinguish installer-managed files from project-owned files.
3. Compare observed paths to the expected adopter layout; record missing versus deliberately absent items without recreating removed host policy files.
4. Extract only evidenced languages, build commands, dependencies and project conventions; mark unavailable information UNKNOWN and link each observation to its path.
5. Look for both `docs/00-project/project-profile.md` and legacy `docs/PROJECT_PROFILE.md` (and any established project-owned equivalent); reconcile existing content before selecting a canonical path, never silently create a second authoritative profile. Record conflict and ownership before proposing edits.
6. Write the canonical project profile with repository map, current state, unresolved owners, source references and safe follow-up options; do not run other skills.

## Decision rules and boundaries

- Do not replace install.sh, overwrite starter files, invent a technology stack or write the PRD.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/project-profile.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
