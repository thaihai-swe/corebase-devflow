---
name: devflow-system-knowledge
description: On explicit request, curate source-backed project lessons.
---

Record reusable findings, scope and freshness in `docs/knowledge/lessons/{work_id}.md`.

**Requires:** A knowledge topic, a source-backed finding and any record being revised.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/engineering/conventions.md --outline`.
3. Follow `references/procedure.md`. Use `templates/knowledge-record.md`. Update `docs/knowledge/index.md` for indexed lessons.

**Limits:** Do not turn unverified notes into binding rules or create a hidden memory database.

**Example:** “Capture the recurring timezone bug.” Link the failing case and revision to the conditions where the lesson applies.

**Recovery:** If source validation fails, flag drift to the owner. Do not silently refresh the digest.
