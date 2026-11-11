# One-skill manual invocation and portable handoffs

**Normative:** The user must explicitly invoke each `devflow-*` skill. A general request to complete multiple engineering stages is **not** a standing authorization for later skills. After finishing this invocation, recommend the next skill but do not execute or select it. Supported hosts should disable implicit invocation; for unknown hosts, these written rules are advisory rather than an enforceable security mechanism.

## Per-skill operating contract

1. Check the selected skill's `references/contract.json` and relevant project rules; evaluate required, conditional and optional inputs (see [context selection](context-selection.md)).
2. Produce only the stage-owned artifact, or a gap/blocker report where inputs are inadequate. Preserve established project IDs and paths; default paths are suggestions.
3. Record the current work ID, sources and known revisions, working-tree uncertainty, and artifact status. Do not invent tests, approvals or executed actions.
4. Recheck changed upstream sources and record impacted documents/evidence per [change impact](change-impact-rules.md).
5. Finish with exact output location and next **suggested** skill; wait for another explicit user invocation.

## Minimum portable handoff fields

| Field | Requirement |
|---|---|
| `work_id` | Stable work identifier and scope |
| `producing_skill` | Exact manually invoked skill |
| `artifact_path` | Owned existing output or blocker report |
| `sources` | Path/URI, authority role, revision or `UNKNOWN`, observed state |
| `output_status` | `DONE_WITH_EVIDENCE`, `PARTIAL`, or `BLOCKED` (execution report status; not approval) |
| `evidence_status` | Actual `PASS`/`FAIL`, or `NOT_RUN`, `BLOCKED`, `DEFERRED`, `WAIVED` with provenance |
| `blockers` | Open questions, conflicts, incomplete mandatory inputs, stale sources |
| `suggested_next_manual_skill` | Optional suggestion, never an invoked action |

Also record completed/pending task IDs, one next bounded action, source snapshot (revision and CLEAN/DIRTY/UNKNOWN), `recheck_required`, changed/impacted paths, decisions and actual reviewer approvals when applicable. Unknown or dirty state must not be represented as current without checking. Legacy inline records remain readable with explicit completeness warnings. Plain text, a Markdown table, YAML frontmatter, or the optional `devflow-context-json` block can represent this record. A handoff is not a permission grant or an approval. See [engineering integrity](engineering-integrity.md) and [knowledge freshness](knowledge-and-freshness.md).

## Scope-adaptive working paths

Milestone planning creates one feature identity and scoped `feature.md`. The chosen feature then uses specify (completes `feature.md` behavior sections) → design → tests → tasks → implement → verify; milestone verification aggregates feature and integration evidence. A feature is the delivery unit, tasks are its implementation activities. Bug fixes, brownfield changes, architecture decisions and milestone cycles may enter at other stages when prerequisites already exist. **Every arrow is a separately invoked skill**, not a state machine or automated task runner. Never bypass essential security, evidence or independent approval checks.

## Resume and change control

When resuming, compare source references, Git revision and working-tree state where available. Check completed and pending task IDs, source revisions, evidence and blockers before continuing; a handoff cannot invoke another skill. Treat stale results as historical until revalidated. If freshness cannot be checked, report `UNKNOWN` instead of reusing a prior PASS as current. Keep the handoff concise and preserve exact paths and blockers.

Read-only resumption may compare recorded SHA-256 digests and working-tree state before the user-invoked skill continues. Use the optional embedded `context_assurance` and `change_assessment` metadata when appropriate; do not create separate mandatory records, invoke a next skill or infer completion from a fresh hash alone.
