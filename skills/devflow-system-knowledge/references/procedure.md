# devflow-system-knowledge — engineering procedure

## Required context and entry

Run `corebase-devflow context get --file docs/project/conventions.md --outline --format slim`. Inspect `docs/project/memory/INDEX.md` if present.

## Work method

1. Select one scoped knowledge question, retro capture, engineering convention, or glossary term and name its bounded domain and intended consumers.
2. Read the canonical source or observed implementation with exact revision/digest; classify each assertion as `OBSERVED | APPROVED | PROPOSED | SUPERSEDED`.
3. Inspect existing glossary, conventions, and `docs/project/memory/INDEX.md` for aliases, duplicates, stale examples, or contradictions.
4. Capture reusable lessons as structured **`(Cue, Lesson, Evidence)`** triples: **Cue** (exact condition/symptom when to apply), **Lesson** (what to do/avoid), and **Evidence** (source path + revision).
5. Separate **Domain-specific** lessons (project `conventions.md` / `memory/`) from **Invariant** lessons (kit-wide rules routed to `devflow-system-maintain` rather than silently editing kit files).
6. Record standards as navigational pointers (ID, applicability, canonical link, exemplar, owner, review trigger) and glossary entries with bounded context and supersession pointers.
7. Update `docs/project/memory/INDEX.md` (`| Domain | Cue | Scope | Record path | Status |`) so future skills load only matching-cue records on demand; preserve `SUPERSEDED` links.

## Decision rules and boundaries

- Keep durable notes under `docs/project/memory/`. Never promote unreviewed notes or repo comments into binding instructions, pollute `INDEX.md` with trivial one-off facts, mark stale lessons anything other than `SUPERSEDED`, create a hidden memory database, or silently edit another owner's authoritative document.

## Output and handoff

Populate `templates/knowledge-record.md` at `docs/project/memory/{work_id}.md` and update `docs/project/memory/INDEX.md` when adding or superseding cue-indexed lessons. Return the minimum portable handoff; suggest no automatic next skill.

## Acceptance checklist

- [ ] Every knowledge claim and `(Cue, Lesson, Evidence)` entry cites a canonical source with known/unknown freshness.
- [ ] Domain-specific vs. invariant scope, standard applicability, and glossary bounded context are explicit.
- [ ] `docs/project/memory/INDEX.md` updated for cue-based lookup; conflicts and supersession pointers preserved.
- [ ] Unreviewed notes are not promoted into approved policy; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
