# devflow-system-knowledge — engineering procedure

## Required context and entry

Run `corebase-devflow context get --file docs/project/conventions.md --outline --format slim` and read `references/contract.json`.

## Work method

1. Select one scoped knowledge question, retro capture, engineering convention, or glossary term and name its bounded context and intended consumers.
2. Read the canonical source or observed implementation with exact revision/digest; classify each assertion as `OBSERVED | APPROVED | PROPOSED | SUPERSEDED`.
3. Inspect existing glossary, conventions, and memory notes for aliases, duplicates, stale examples, or contradictions.
4. Record standards as navigational pointers (stable ID, applicability, canonical link, verified exemplar, owner, review trigger) rather than duplicating normative specs.
5. Record glossary entries with term, aliases, bounded context, definition source, status, and supersession pointer.
6. Preserve `SUPERSEDED` links and flag conflicts or missing authority for owner review.

## Decision rules and boundaries

- Keep durable notes under `docs/project/memory/`. Never promote unreviewed notes or repo comments into binding instructions, create a hidden memory database, or silently edit another owner's authoritative document.

## Output and handoff

Populate `templates/knowledge-record.md` at `docs/project/memory/{work_id}.md` (or reconciled equivalent). Return the minimum portable handoff; suggest no automatic next skill.

## Acceptance checklist

- [ ] Every knowledge claim cites a canonical source with known/unknown freshness.
- [ ] Standard applicability and glossary bounded context are explicit.
- [ ] Conflicts and supersession pointers are preserved, never silently erased.
- [ ] Unreviewed notes are not promoted into approved policy; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
