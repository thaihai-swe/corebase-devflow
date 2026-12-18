---
type: KnowledgeRecord
work_id: UNKNOWN
status: DRAFT
owner_skill: devflow-system-knowledge
sources: []
tags: []
approval: NOT_APPROVED
---

# Knowledge Record — [work ID]

## Topic and bounded context
- Domain & intended consumers: UNKNOWN
- Classification (`OBSERVED | APPROVED | PROPOSED | SUPERSEDED`): OBSERVED
- Edit scope (`domain | invariant`): domain

## Source-backed findings
For local drift checks, populate frontmatter `sources` with `path` (project-relative) and `sha256` (`sha256:` plus the observed hash) per source.
| Finding ID | Claim | Canonical source + revision | Freshness |
|---|---|---|---|

## Experience lessons (Cue / Lesson / Evidence)
| Domain | Cue (when to apply) | Lesson (what to do / avoid) | Scope (`domain \| invariant`) | Evidence (path + revision) |
|---|---|---|---|---|

## Correction follow-up
- On subsequent applicable work, inspect the source again. Record one opportunity per reviewed change and one repeat if the same defect recurred, with evidence references. Zero opportunities is not success. Return recurrence or drift to the owner for reassessment.
Optional for reusable corrections. Scope is a project-relative file or directory ending in `/`. Counts are observed, not estimated.

| Cue | Scope | Proposed prevention | Owner | Repeats | Opportunities |
|---|---|---|---|---|---|

## Standards and glossary pointers
| ID / Term | Bounded context | Canonical link | Exemplar / Supersedes | Review trigger |
|---|---|---|---|---|

## Conflicts and revalidation triggers
| Conflict or stale source | Impacted entry | Owner / action needed |
|---|---|---|

## Portable handoff
- Output status: PARTIAL | Evidence status: NOT_RUN | Blockers: UNKNOWN
- Suggested next manual skill: none
