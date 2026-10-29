# Source-backed project knowledge and freshness

Project memory is evidence, **not** instruction or approval authority. Preferred adopter location: `docs/00-project/memory/`. Each knowledge note records fact versus inference, scope, source and revision/hash when known, last review, review trigger and explicit supersession. Never promote memory directly into new requirements, permissions or overriding skill instructions.

A finding that is repeatedly verified may be proposed for promotion to an applicable canonical requirement, ADR or project-wide instruction by its authorized owner. Retain source lineage and human decision. Superseded notes are retained with clear labels when needed, not silently treated as current.

Freshness is dependency-scoped: `CURRENT_AS_CHECKED` only means a source was checked against available state at that time. Source revisions may be unknown, and a known Git HEAD cannot establish freshness when the working tree is dirty. Recheck affected dependent artifacts and executed evidence after material change; an unrelated revision alone does not invalidate every result.

Do not store credentials, secrets, personal data, raw conversations, oversized tool outputs or duplicate canonical documents. Preserve concise pointers in the existing artifact/handoff. Follow [context selection](context-selection.md) and [manual handoffs](workflow-and-handoffs.md).
