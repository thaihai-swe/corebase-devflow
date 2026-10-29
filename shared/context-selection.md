# Context selection and freshness protocol

For each skill invocation:

1. Define the work ID, change boundary, expected deliverable, host permissions and prerequisites.
2. Load current project instructions and the **mandatory** canonical documents referenced by the selected work scope (approved requirements, applicable ADRs, interfaces, existing source/tests). Required inputs come first.
3. Use targeted repository searches and section-level reads for dependent code and tests. Add optional files only when their relevance changes the outcome. Do not load the whole repository by default.
4. Record each material source path and the available revision (Git commit/working tree state, digest or timestamp). Source references are evidence of inspection, not proof of freshness or approval.
5. If a required source is missing, ambiguous, contradictory or superseded, label it `UNKNOWN`, `STALE` or `BLOCKED`, as appropriate. Do not silently truncate mandatory input for token savings.
6. Check known source changes before handoff and before reusing any earlier verification. If affected, follow `change-impact-rules.md`.
7. Preserve the source lineage in output metadata (`source_refs`) and handoff; avoid duplicating long source documents in transcripts.

The AI coding host controls tokens and context. This is an operating checklist, not a compiler, guaranteed dependency scanner, persistent memory service, or automatic freshness detector.
