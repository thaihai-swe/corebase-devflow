---
name: devflow-system-knowledge
description: Curate durable project knowledge with sources, scope, freshness and trust, without promoting notes into requirements.
---

# devflow-system-knowledge

- **Owns:** `docs/knowledge/lessons/{work_id}.md`, `docs/knowledge/index.md` · **Avoid:** Do not turn unverified notes into binding instructions or create a hidden memory database.
- **Entry:** Run `corebase-devflow context get --file docs/engineering/conventions.md --outline --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/knowledge-record.md`. Validate against `## Acceptance checklist`.
- **Manual next:** none.
