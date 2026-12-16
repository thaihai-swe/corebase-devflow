# devflow-system-knowledge — engineering procedure

## Required context and entry

Use the skill entry once. Inspect `docs/project/memory/index.md` (or legacy `INDEX.md`) if present.

## Work method

1. Select one scoped knowledge question, retro capture, convention, or glossary term; name its bounded domain and consumers.
2. Run `corebase-devflow check --docs --knowledge-map --scope-path PATH --format slim` for matching standards and drift (omit scope for all; JSON for links). Review affected consumers; propose corrections to owners, never silently refresh hashes. Read the canonical source with revision/digest; classify each assertion as `OBSERVED | APPROVED | PROPOSED | SUPERSEDED`.
3. Check glossary, conventions, and `docs/project/memory/index.md` for aliases, duplicates, stale examples, or contradictions.
4. Record reusable lessons as `(Cue, Lesson, Evidence)` triples (exact trigger, what to do/avoid, source path + revision).
   - Keep one-off corrections in the work record. For a recurring issue, cite the source and digest, check conflicting practices and propose a scoped prevention (convention, decision or regression test) with an owner. Leave it PROPOSED until separately reviewed. Do not install checks or change permissions.
   - Reassess recurrence and drift with the owner (see template).
5. Route **Domain-specific** lessons to `conventions.md` / `memory/` and **Invariant** kit-wide lessons to `devflow-system-maintain`.
6. Keep OKF v0.3 frontmatter (`type: KnowledgeRecord`, `sources`, `tags`, optional `generated`/`verified`/`stale_after`) alongside DevFlow `work_id`/`status`/`approval`. Record standards and glossary entries as navigational pointers with bounded context and supersession.
7. Update `docs/project/memory/index.md` (`| Domain | Cue | Scope | Record path | Status |`) and preserve `SUPERSEDED` links; log durable doc changes in `docs/log.md`.

## Decision rules and boundaries

- Store durable notes under `docs/project/memory/`. Never promote unreviewed notes into binding instructions, add trivial one-off facts to `index.md`, drop `SUPERSEDED` markers, create a hidden memory DB, or edit another owner's authoritative doc.

## Output and handoff

Write `docs/project/memory/{work_id}.md` from `templates/knowledge-record.md` and update `docs/project/memory/index.md`. Optionally run `corebase-devflow okf validate --format slim`. Return the minimum portable handoff; suggest no automatic next skill.

## Acceptance checklist

- [ ] Every claim and `(Cue, Lesson, Evidence)` cites a canonical source with freshness and OKF frontmatter (`type: KnowledgeRecord`, `sources`).
- [ ] Domain vs. invariant scope, standard applicability, and glossary bounded context are explicit.
- [ ] `docs/project/memory/index.md` updated; conflicts and supersession pointers preserved.
- [ ] Unreviewed notes not promoted into policy; Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md` complete.
