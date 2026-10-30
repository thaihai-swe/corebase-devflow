# Source-backed project knowledge and freshness

Project memory is evidence, **not** instruction or approval authority. Preferred adopter location: `docs/00-project/memory/`. Each knowledge note records fact versus inference, scope, source and revision/hash when known, last review, review trigger and explicit supersession. Never promote memory directly into new requirements, permissions or overriding skill instructions.

The engineering-conventions and glossary indexes are navigational tables in the existing project foundation files, not competing repositories of rules. Standards require bounded path scope, canonical source, optional exemplar, VERIFIED/PROPOSED/STALE/CONFLICTED status, observed revision and review trigger. Glossary entries require aliases, bounded context, canonical source, review state, last verification and supersession. A term may differ by domain, but conflicting verified meanings in one domain must be surfaced. Unknown stack or absent index is UNKNOWN, not approval to assume conventions. Only matching references should enter a skill context.

A finding that is repeatedly verified may be proposed for promotion to an applicable canonical requirement, ADR or project-wide instruction by its authorized owner. Retain source lineage and human decision. Superseded notes are retained with clear labels when needed, not silently treated as current.

Freshness is dependency-scoped: `CURRENT_AS_CHECKED` only means a source was checked against available state at that time. Source revisions may be unknown, and a known Git HEAD cannot establish freshness when the working tree is dirty. Recheck affected dependent artifacts and executed evidence after material change; an unrelated revision alone does not invalidate every result.

Do not store credentials, secrets, personal data, raw conversations, oversized tool outputs or duplicate canonical documents. Preserve concise pointers in the existing artifact/handoff. Follow [context selection](context-selection.md) and [manual handoffs](workflow-and-handoffs.md).


Local source hashes can be rechecked read-only with `tools/context_harness.py resume` after a manually selected skill resumes. No previous conversation, cached retrieval, or Git HEAD alone proves a working tree is unchanged. All changed, missing, unverified, conflicted or superseded sources need human/model review rather than silent reuse.
