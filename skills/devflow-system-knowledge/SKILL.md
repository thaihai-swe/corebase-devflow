---
name: devflow-system-knowledge
description: Use when explicitly asked to curate source-backed project lessons.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [knowledge, provenance]
---

# devflow-system-knowledge

## Purpose
Record reusable findings, scope and freshness in `docs/knowledge/lessons/{work_id}.md`.

## Prerequisites
A knowledge topic, a source-backed finding and any record being revised.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/engineering/conventions.md --outline`.
3. Follow `references/procedure.md`. Use `templates/knowledge-record.md` as the lesson template. Update `docs/knowledge/index.md` for indexed lessons.

## Limitations
Do not turn unverified notes into binding rules or create a hidden memory database.

## Examples
“Capture the recurring timezone bug.” Link the failing case and revision to the conditions where the lesson applies.

## Troubleshooting
If source validation fails, flag drift to the owner. Do not silently refresh the digest.
