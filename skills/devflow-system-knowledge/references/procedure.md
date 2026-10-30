# devflow-system-knowledge — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-system-knowledge`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Select one scoped knowledge question, convention or terminology change and identify its bounded domain and intended consumers.
2. Read the canonical source or observed implementation with revision/digest; classify each assertion as observed, approved, proposed or superseded.
3. Check existing glossary, conventions and knowledge notes for aliases, duplicate entries, outdated examples and contradictory meanings.
4. Maintain standards as navigational links with stable ID, applicability, canonical source, verified exemplar (if available), owner and review trigger.
5. Maintain glossary entries with term, aliases, bounded context, definition, authoritative source, status and supersession pointer.
6. Record missing authority and verification triggers without promoting repository comments or historical notes into higher-priority instructions.
7. Write a focused knowledge record with changed index references and owner-defined revalidation conditions; handoff only when a separate user-selected task genuinely needs it.

- Use verified source-backed glossary and convention evidence rather than treating contextual notes as higher-priority instructions. If a previous project document is SUPERSEDED, retain its canonical reference and identify its replacement.

## Decision rules and boundaries

- Do not turn unverified notes into binding instructions or create a hidden memory database.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/knowledge-record.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
