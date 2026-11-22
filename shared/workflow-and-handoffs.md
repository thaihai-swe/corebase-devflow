# One-skill manual invocation and portable handoffs

**Normative:** The user must explicitly invoke each `devflow-*` skill. A general request to complete multiple engineering stages is **not** a standing authorization for later skills. After finishing this invocation, recommend the next skill but do not execute or select it. Supported hosts should disable implicit invocation; for unknown hosts, these written rules are advisory rather than an enforceable security mechanism.

## Per-skill operating contract

Every selected skill entry delegates common execution rules here. Read this section on every invocation; read the portable handoff section when producing the handoff. Missing, stale, partial or contradictory mandatory context is BLOCKED until resolved. Preserve IDs, provenance and uncertainty. Structural validation is not engineering approval. Apply only relevant procedure steps and use bounded retrieval when needed; retrieval grants no permission.

1. Check the selected skill's `references/contract.json` and relevant project rules; evaluate required, conditional and optional inputs (see [context selection](context-selection.md)).
2. Produce only the stage-owned artifact, or a gap/blocker report where inputs are inadequate. Preserve established project IDs and paths; default paths are suggestions.
3. Record the current work ID, sources and known revisions, working-tree uncertainty, and artifact status. Do not invent tests, approvals or executed actions.
4. Inspect repository evidence before factual claims; separate facts, proposals, checks and approvals. Recheck changed upstream sources, report affected owners/work IDs and record impact per [change impact](change-impact-rules.md). Never edit another skill’s authoritative output. Bounded context helpers cannot establish approval; unavailable checks remain NOT_RUN.
5. Finish with exact output location and next **suggested** skill; wait for another explicit user invocation.

Project foundations remain project-owned after installation. Initialization maintains identity and routing; discovery records observations and unknowns; definition owns product scope and an explicitly requested applicable SRS; architecture
owns system structure and separate ADRs. Work skills own the artifacts under their work folder. Knowledge records point to canonical sources, verification assesses evidence, and maintenance diagnoses consistency. Maintainers reconcile
shared indexes and standards. No workflow rewrites all project documents or treats a starter as an approved input. See [document authority](artifact-contracts.md#documentation-foundation-and-authority).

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

Also record completed/pending task IDs, one next bounded action, source snapshot (revision and CLEAN/DIRTY/UNKNOWN), `recheck_required`, changed/impacted paths, decisions and actual reviewer approvals when applicable. Unknown or dirty state
must not be represented as current without checking. Legacy inline records remain readable with explicit completeness warnings. Plain text, a Markdown table, YAML frontmatter, or the optional `devflow-context-json` block can represent this
record. A handoff is not a permission grant or an approval. See [engineering integrity](engineering-integrity.md) and [knowledge freshness](knowledge-and-freshness.md).

## Scope-adaptive working paths

An explicitly invoked engineering-specify skill can create standalone work requirements from a user objective at `artifacts/{work-id-and-name}/requirements.md`. Applicable project requirements constrain the work; a milestone is not
required. New work IDs use independent FEAT/BUG/EN namespaces; existing IDs are preserved. Work can proceed through specify → design → tests → tasks → implement → verify when those stages are needed. Existing authoritative task, design and
regression decisions may satisfy scoped inputs without creating extra files; skipping a document never skips necessary acceptance, security or evidence decisions.

Optional milestone planning references work IDs and paths at `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`; it may propose allocations but cannot create or own work requirements. Separate milestone requirement allocations
are optional and local to that milestone directory, never docs/. Release readiness lives at `artifacts/releases/{release-id-and-name}/release-readiness.md`, independent of milestones. A named milestone closure assessment may produce
separate milestone-verification.md evidence only when applicable. Neither recommendation grants approval. **Every arrow is a separately invoked skill**, not a state machine or automated task runner. Bug fixes, brownfield changes and
architecture work may enter at a later stage when its actual prerequisites already exist.

## Resume and change control

When resuming, reuse the existing handoff and canonical artifacts; update only fields affected by the selected work instead of regenerating upstream documents. Compare material source references, Git revision and working-tree state where
available. Check completed and pending task IDs, evidence, decisions and blockers before continuing; a handoff cannot invoke another skill. Recheck sources and checks affected by changes, record impact and rerun the affected checks as
needed. Treat stale results as historical until revalidated. If freshness cannot be checked, report `UNKNOWN` instead of reusing a prior PASS as current. Keep the handoff concise and preserve exact paths, approvals and blockers.

Read-only resumption may compare recorded SHA-256 digests and working-tree state before the user-invoked skill continues. Use the optional embedded `context_assurance` and `change_assessment` metadata when appropriate; do not create
separate mandatory records, invoke a next skill or infer completion from a fresh hash alone.

For structured tasks, derive handoff progress from canonical `implementation-tasks.yaml`; handoff summaries are transient views, not another authoritative progress file. Use `task show` for selected task context and `--history` only when prior attempts are relevant.

## Applicability and reuse across stage boundaries

The invoking skill is responsible for applying the `necessity` and `condition` fields in its own `references/contract.json`; `required` cannot be waived because a previous handoff suggests the stage, and `conditional` must be resolved
whenever its condition is true. A reused project artifact is acceptable only if it contains the relevant current and authoritative scoped decisions; a filename or template placeholder alone is not evidence. Report source path, authority,
revision and applicable sections.

For a bounded implementation without canonical YAML, the required user authorization and current scope/acceptance/validation decisions must still be resolved from authoritative sources. Structured plans and their field-owned transitions are
mandatory when applicable, but are not manufactured solely to create an extra ceremony. Independently executed checks and quality review remain required as dictated by risk. The implement skill cannot own the verify skill's assessment or
the human's approvals.

The full 16-skill input/output routing table is maintained as a design-level navigation aid in [`docs/design/workflow-design.md`](../docs/design/workflow-design.md); individual contracts and stage procedures remain canonical.

## Cross-skill context reuse boundary

The next skill maps source references to its own input roles. `context reuse` is the explicit-request planner; `reuse-auto` derives bindings from existing receipts. Decisions are `REUSE_REFERENCE`, `READ_SECTION`, `REFRESH`, `BLOCK` and
`EXCLUDE`. An unchanged digest permits reference reuse only when a prior conclusion suffices; retrieve required details otherwise. A missing or changed mandatory source must be resolved before readiness. Receipts are disposable cache
metadata, never canonical knowledge or approval.

## Engineering handoff and context assembly

After writing the owned canonical artifact, invoke `corebase-devflow context handoff-create --project . --work-id WORK_ID --skill CURRENT_SKILL` to record a **derived, non-authoritative** receipt of observed output paths and SHA-256
digests. No handwritten JSON request is necessary. If a structured context plan was used, provide `--source-plan PATH` to include observed input provenance; never invent missing digests or completion evidence. A failed handoff preparation
is a diagnostic, not evidence that the engineering stage succeeded.

At the beginning of the next **explicitly invoked** skill, use `corebase-devflow context reuse-auto --project . --work-id WORK_ID --skill NEXT_SKILL --from-skill PREVIOUS_SKILL`. Resolve conditional roles through explicit `--not-applicable
ROLE` (with justification in the engineering record) or `--source ROLE=PATH`; do not guess applicability. Review every `READ_SECTION`, `REFRESH`, and `BLOCK` and independently retrieve needed content. No resolver output proves semantic
sufficiency or human approval. Never assume provider prompt-cache hits or that previous messages remain in the model context; an optional host-context assertion is advisory only. Keep skill instructions stable and load task-specific
excerpts only when necessary.

### Bounded assembly and consistency

Use `context assemble` with the previous handoff when actual selected excerpts are needed; `reuse-auto` remains the smaller reference-only plan. Choose exact heading, reference or symbol selectors and resolve all applicability/freshness
blockers. Do not reload prior skill instructions or assume earlier messages are still present. Use one relevant structural check (`workflow converge` for cross-artifact convergence or `assurance consistency` for declared consistency) when
needed. Reuse current findings covering the same scope/revisions instead of running both by default. Recheck changed or incomplete evidence; neither command replaces independent engineering review or grants approval.

Substitute actual work ID and skill names in commands. Run reuse or assembly only when prior work is relevant; choose one, not both by default. If no receipt exists, omit `--from-skill` on `context assemble` or `context reuse-auto` for
fresh contract-based resolution. Bind applicable conditional and optional inputs explicitly in that mode. A named but missing, invalid or stale receipt is not silently treated as fresh context. Do not create receipts or invoke helpers for a
stage that has not produced its owned output. If Python or the helper is unavailable, apply equivalent source checks manually and record automation NOT_RUN.

Use compact transport for selected excerpt-heavy responses when the consumer supports numbered line pairs.
For one source and multiple known IDs or a shared policy heading, use direct `context sources` selectors instead of generating a request file.
See [compact and direct retrieval](context-selection.md#compact-and-direct-retrieval).

### Adaptive routes

`workflow route` recommends the shortest safe route; explicit risk flags are minimum escalation signals, not exhaustive risk detection. The route is not a skill executor or an approval.
