# One-skill manual invocation and portable handoffs

**Normative:** The user must explicitly invoke each `devflow-*` skill. A general request to complete multiple engineering stages is **not** a standing authorization for later skills. After finishing this invocation, recommend the next skill but do not execute or select it. Supported hosts should disable implicit invocation; for unknown hosts, these written rules are advisory rather than an enforceable security mechanism.

## Per-skill operating contract

1. Check the selected skill's `references/contract.json` and relevant project rules; evaluate required, conditional and optional inputs (see [context selection](context-selection.md)).
2. Produce only the stage-owned artifact, or a gap/blocker report where inputs are inadequate. Preserve established project IDs and paths; default paths are suggestions.
3. Record the current work ID, sources and known revisions, working-tree uncertainty, and artifact status. Do not invent tests, approvals or executed actions.
4. Recheck changed upstream sources and record impacted documents/evidence per [change impact](change-impact-rules.md).
5. Finish with exact output location and next **suggested** skill; wait for another explicit user invocation.

Project foundations remain project-owned after installation. Initialization maintains identity and routing; discovery records observations and unknowns; definition owns product scope and an explicitly requested applicable SRS; architecture owns system structure and separate ADRs. Work skills own the artifacts under their work folder. Knowledge records point to canonical sources, verification assesses evidence, and maintenance diagnoses consistency. Maintainers reconcile shared indexes and standards. No workflow rewrites all project documents or treats a starter as an approved input. See [document authority](artifact-contracts.md#documentation-foundation-and-authority).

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

An explicitly invoked engineering-specify skill can create standalone work requirements from a user objective at `artifacts/{work-id-and-name}/requirements.md`. Applicable project requirements constrain the work; a milestone is not required. New work IDs use independent FEAT/BUG/EN namespaces; existing IDs are preserved. Work can proceed through specify → design → tests → tasks → implement → verify when those stages are needed. Existing authoritative task, design and regression decisions may satisfy scoped inputs without creating extra files; skipping a document never skips necessary acceptance, security or evidence decisions.

Optional milestone planning references work IDs and paths at `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`; it may propose allocations but cannot create or own work requirements. Separate milestone requirement allocations are optional and local to that milestone directory, never docs/. Release readiness lives at `artifacts/releases/{release-id-and-name}/release-readiness.md`, independent of milestones. A named milestone closure assessment may produce separate milestone-verification.md evidence only when applicable. Neither recommendation grants approval. **Every arrow is a separately invoked skill**, not a state machine or automated task runner. Bug fixes, brownfield changes and architecture work may enter at a later stage when its actual prerequisites already exist.

## Resume and change control

When resuming, reuse the existing handoff and canonical artifacts; update only fields affected by the selected work instead of regenerating upstream documents. Compare material source references, Git revision and working-tree state where available. Check completed and pending task IDs, evidence, decisions and blockers before continuing; a handoff cannot invoke another skill. Recheck sources and checks affected by changes, record impact and rerun the affected checks as needed. Treat stale results as historical until revalidated. If freshness cannot be checked, report `UNKNOWN` instead of reusing a prior PASS as current. Keep the handoff concise and preserve exact paths, approvals and blockers.

Read-only resumption may compare recorded SHA-256 digests and working-tree state before the user-invoked skill continues. Use the optional embedded `context_assurance` and `change_assessment` metadata when appropriate; do not create separate mandatory records, invoke a next skill or infer completion from a fresh hash alone.

For structured tasks, derive handoff progress from canonical `implementation-tasks.yaml`; handoff summaries are transient views, not another authoritative progress file. Use `task show` for selected task context and `--history` only when prior attempts are relevant.
