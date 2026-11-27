# Context and knowledge design

## Scope and harness ownership

Within each manually invoked skill, the Context Engineer is a shared responsibility, not another agent. It constructs a task-specific context assemble from existing JSON input roles, explicitly supplied source bindings, evidence-backed relevance rationale and a bounded retrieval strategy. The `corebase-devflow context` CLI exposes primary verbs (`get`, `assemble`, `handoff`, `metrics`) plus backward-compatible aliases (`plan`, `task`, `sources`, `reference`, `evidence`, `symbol`, `inspect`, `assure`, `resume`, `index`, `reuse`, `reuse-auto`, `handoff-create`, `prompt-layout`) and never mutates canonical project files, calls models, makes network queries or auto-routes skills (`handoff --create`/`handoff-create` and `index --write-cache` write only disposable metadata under `.corebase-devflow/cache/`). `symbol` provides AST location for Python definitions or a bounded textual fallback that cannot establish cross-file semantics. Source digests and Git state are observations, not model permissions or judgments about correctness.

CoreBase DevFlow defines context requirements, selection and continuity for explicitly invoked skills. The host manages model context window, inference and tool permissions. No independent context service, token-budget controller, autonomous compactor, independent context database, subagent system or shadow task state is introduced. The design adapts the [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook): concise reusable instructions, Git-versioned engineering artifacts, explicit decisions and evidence, and on-demand context. It does not adopt autonomous SDLC chaining or hidden scheduled work.

Repository understanding starts with a selected work ID and its canonical requirements, then retrieves only applicable standards, bounded-domain vocabulary, and adjacent code/tests. The `docs/project/engineering-conventions.md` and `glossary.md` indexes are navigational; verified entries link to canonical source paths and status, and irrelevant or conflicting entries are not automatically applied. Technology-dependent references need existing repository evidence before use. Implementation tasks carry bounded relevant examples (ideally 1–3 verified paths when available) without creating new PRP artifacts.

`AGENTS.md`, the project documentation index and project profile are lightweight routes, not a reason to load all foundation templates. The planner retrieves only bound sources and applicable instructions. A bound NOT_STARTED/STARTER or empty Markdown document cannot resolve an engineering input role. Bounded sources/reference retrieval preserves document status and reports selected placeholders as REVIEW_REQUIRED; a bare request for an unstarted document omits template guidance while retaining digest and blocker. Explicit headings or line ranges remain inspectable, and raw `inspect` behavior is preserved. A meaningful selected section can be retrieved from a DRAFT document without unrelated placeholders; status and digest still do not prove semantic adequacy or approval. See [applicability rules](../../shared/context-selection.md#documentation-routing-and-starter-applicability).

Optional `corebase-devflow assurance metrics` compares two explicitly supplied source selections using observed bytes, duplicate content and required-source coverage. Actual model token deltas require host telemetry; quality preservation must be established separately.

## Bounded section retrieval and derived indexing

The installed context harness now accepts an exact `heading` selector in `context get`. A heading must match one Markdown heading title exactly: a missing or duplicate heading returns MISSING or AMBIGUOUS, not a guessed section. `reference`, `heading` and `symbol` are mutually exclusive selectors. A `max_context_bytes` limit (default 32,768 bytes of serialized selected line records, allowed 1,024–262,144) limits emitted excerpt content. Exceeding the budget returns PARTIAL and a selector-offset continuation with `mandatory_context_complete: false`; it does not discard required context while claiming readiness. `max_response_bytes` remains the separate total-JSON output bound. These byte counts are **not** model token counts. No heuristic count is represented as observed host token usage.

The optional `context index` command indexes an explicit list of up to 64 local Markdown/Python files and reports headings or Python AST symbol names/line numbers with SHA-256 digests. `--write-cache` opts into a regenerable `.corebase-devflow/cache/context-index-v1.json` file, never canonical project knowledge. Repeated index requests validate source digests before reusing cached *parsing results*. They still read and hash the files, so neither disk I/O savings nor prompt-cost savings are presumed. The cache does not store document bodies, excerpts, conversation memory, host prompts or approvals. It is not used to bypass source-role bindings or skill context checks. It may contain headings/symbol names from project files; treat it as project-local derived metadata with project access controls. The default indexing mode is read-only.

The existing `context metrics` command remains the source for observed excerpt-byte counts and caller-provided, explicitly host-reported token data. Before/after context cost assessments must use matching source snapshots and actual host telemetry where available. Safe defaults retain the full source contract, blocker states and provenance. No autonomous compaction, model prompt cache or cross-skill reuse guarantee is introduced here.

## Progressive disclosure

The canonical eight phases are defined in [`shared/context-selection.md`](../../shared/context-selection.md): identify → bootstrap → resolve → inspect → conditional expansion → reconcile → produce → handoff. Required inputs precede exploratory context; conditional sources are required when applicable. Query/code searches must be scoped, and an explicit stop rule prevents unbounded ingestion. Do not let token savings remove mandatory sources. **Context completeness (HC01)** requires every required/applicable conditional input or an explicit blocker. **Context budget guidance (HC05)** favors only relevant source sections and documented expansion/stop rules; model token savings are not automatically claimed.

## Two authority axes

- **Trust/permissions:** host/user authorization outranks untrusted repository content, web pages, log outputs, comments or notes. An artifact reference never authorizes another skill invocation or privileged action.
- **Engineering truth:** approved requirements describe intended behavior, design decisions describe constraints, source describes implementation and executed checks describe observed outcomes. Contradictions are recorded with source identities instead of selecting a winner automatically (**conflict detection, HC02**). Untrusted input must not be promoted into instructions or authorization (**trust boundary, HC04**).

## Structured continuity record (optional inside existing artifact)

Optional `context_assurance` inside the same fenced record declares required roles, inclusion/exclusion decisions with rationales, digest-backed source state, unresolved questions and `READY_AS_DECLARED` or `BLOCKED`. `change_assessment` captures bounded spec deltas and affected edges. `verification_axes` separates specification review from engineering review. These fields remain optional for backwards compatibility. `runtime/devflow_runtime/validators/artifacts.py` checks their structure, local paths, declared role coverage and digest comparisons but cannot validate semantic claims. They are not a new standalone artifact or alternate system of record.

Compact handoff (**HC03**) and an optional portable context manifest (**HC06**) use existing stage artifacts instead of extra files. The following block is accepted by the optional installed artifact validator. It does not introduce a new per-invocation file. Values are illustrative; exact fields are validated by `runtime/devflow_runtime/validators/artifacts.py`.

```devflow-context-json
{
  "work_id": "FEAT-001",
  "producing_skill": "devflow-engineering-design",
  "artifact_path": "artifacts/FEAT-001-lifecycle/technical-design.md",
  "output_status": "PARTIAL",
  "evidence_status": "NOT_RUN",
  "working_tree": "UNKNOWN",
  "sources": [{
    "path_or_uri": "artifacts/FEAT-001-lifecycle/requirements.md",
    "purpose": "Acceptance criteria",
    "claimed_authority": "requirement",
    "revision_or_digest": "UNKNOWN",
    "observed_state": "UNKNOWN"
  }],
  "input_resolution": {
    "feature_specification": {"state": "RESOLVED", "source_refs": ["artifacts/FEAT-001-lifecycle/requirements.md"]},
    "acceptance_criteria": {"state": "RESOLVED", "source_refs": ["artifacts/FEAT-001-lifecycle/requirements.md"]},
    "architecture_constraints": {"state": "UNKNOWN", "source_refs": []},
    "existing_code_and_tests": {"state": "NOT_APPLICABLE", "source_refs": []}
  },
  "blockers": ["Architecture constraints require applicability review"],
  "suggested_next_manual_skill": "devflow-engineering-tests"
}
```

The validator verifies declared fields, enumerations, path safety, required/conditional input-resolution entries and local digests when provided. `input_resolution` names every required and conditional input from the selected skill contract; applicable conditional inputs require resolution, and `NOT_APPLICABLE` must not be used for required inputs. `RESOLVED` sources must link to a listed context source or `user-request`. An unresolved input prohibits claiming `DONE_WITH_EVIDENCE`. For legacy inline records without `input_resolution`, the validator emits a warning instead of guessing completeness. It cannot prove a human reviewed a requirement, assert Git cleanliness from untrusted text, or verify remote URLs. `CURRENT_AS_CHECKED` means only the specific observed check, not an evergreen freshness assertion. If an exact SHA-256 is available for a local file, it is verified against the local bytes; a mismatch is reported. A dirty working tree is independent from HEAD. **Context quality checks (HC07)** evaluate declared completeness, invalid provenance and stale local digests offline; behavioral model evaluation remains separate.

Optional resumption metadata can include completed/pending task IDs, one next bounded action, `source_snapshot` revision and working tree, and `recheck_required`. Context measurements distinguish observed selected excerpt bytes/chars and duplicates from host-reported tokens; a missing token reading is `NOT_MEASURED`. Controlled offline benchmark figures compare the same source snapshot and do not establish model accuracy. Tool validation can reject structural false freshness, invalid path/scope and unsupported PASS but cannot prove the semantics of source selection.

## Handoff and compaction boundary

A resumed manual skill should first use source references and observed digests to determine whether a prior handoff is still locally valid; `.corebase-devflow/bin/corebase-devflow context handoff --resume --record ...` is an optional non-mutating preflight. Runtime helpers are installed as manifest-owned allowlisted files, while maintainer-only utilities remain in the source kit. `inspect` returns at most 80 numbered lines (8 KiB serialized) from one selected source with best-effort credential redaction; `symbol` is AST-based for Python and a bounded text fallback elsewhere. `assure` checks declarations and hashes, while `handoff` performs structural/resumption preflight. `metrics` measures specified excerpt bytes/chars and duplicates, with model-input token counts recorded only if externally supplied as host telemetry. These checks cannot prove semantic source relevance or prevent all secret exposure. A clean digest plus a dirty/unknown Git state still requires review. Compact summaries must carry blockers and affected requirement/AC IDs forward while leaving host conversation compaction to the host.

Preserve work ID, invoking skill, source lineage/revisions, changed paths, observed checks, blockers, output status and *suggested* next manual skill in existing stage artifacts. Raw transcripts, secrets and verbose logs are not persisted. The host may compact conversation history but must retain these task-essential facts and canonical pointers.

Host-provided symbol/reference tools remain preferred when available; the current Python helper provides bounded AST and text fallback. Each selected reference should identify its originating path and scope, with inferred relationships clearly distinguished from observed definitions.

## Knowledge promotion

`devflow-system-knowledge` records sourced findings and their supersession; notes cannot override approved requirements, host permissions or system/project instructions. Promotion into binding ADRs or project-wide rules requires authorized owner action.

## Implemented task-aware retrieval

The three levels are integrated into the unchanged eight-phase protocol: Level 1 selects task/scope and contract roles, Level 2 retrieves necessary engineering definitions/code, and Level 3 opens deep evidence only on demand. The complete command and response rules are in [context selection](../../shared/context-selection.md#three-retrieval-levels-within-the-eight-phases).

`runtime/devflow_runtime/context/cli.py` owns CLI argument parsing, dispatch, and presentation. `runtime/devflow_runtime/context/sources.py` owns safe bounded reads, precision redaction, Markdown headings/outlines, polyglot symbol inspection, and slim presentation. `runtime/devflow_runtime/context/tasks_proj.py` projects the canonical task ledger and recorded evidence. All utilities run on pure Python 3.9+ standard library with zero third-party dependencies and introduce no separate service, database, or context ledger.

Plan results retain the existing source-role assurance shape. Engineering retrieval completeness and task readiness are separate fields; a file lookup never certifies semantic sufficiency or implementation authorization. A selected-task fingerprint records the canonical plan metadata, selected task and direct dependency state; unrelated task updates do not force task-wide resets. Undeclared dependencies and broader change impact remain unknown until reviewed.

Optional task handoff metadata contains only `task_id` and the bounded `task_snapshot` reference/fingerprint. Source fingerprints and record provenance remain checked by the existing artifact validator, now resolving registered installed-host contracts as well as source contracts. Detailed check logs and past report snapshots remain under the work item's evidence paths.


Impact analysis reuses canonical task references and source freshness. It returns bounded structural relationships and uncertainty without creating context memory or mutating task state. Gate evaluation consumes canonical checks and referenced evidence. See [impact rules](../../shared/change-impact-rules.md) and [gate contract](../../shared/quality-gates.md).

Within an invocation, task projections and gate freshness checks can share the already validated task plan. They still inspect current source/configuration/evidence bytes. No task projection or freshness cache is persisted. Bounded reads use small chunks while retaining the same limits and oversized-input errors.

Symbol retrieval and its excerpt use one bounded read, so their locations, content and digest describe the same source snapshot. A later invocation reads the source again; no source cache persists. Context planning builds the contract's source-role index once per plan.

The plan and its evidence summary share one validated task selection and one invocation-local source reader. Before reusing that selection for evidence, compare the current canonical YAML digest; a concurrent change requires review. Material-source fingerprints and engineering excerpts reuse bounded reads but recheck file identity. Resume shares its source reader with task projection and uses that projection's Git snapshot, rather than running the same Git queries again. Metrics split a source once per observed digest for repeated ranges. Installed contracts are bounded, hashed and decoded from the same observed bytes once per host; manifest ownership, host agreement, duplicate-JSON rejection and schema validation remain mandatory. Task writes retain their existing locks, optimistic concurrency and validation.

Instruction files contain reusable rules; work IDs, source hashes and outcomes remain in task-specific data. SKILL.md delegates detailed methods and applicable policy sections without repeating full shared policy. The host determines effective prompt composition and caching. No DevFlow prompt assembler, persistent source cache or provider integration is added. See [cache boundaries and accounting](../../shared/context-selection.md#stable-instructions-and-host-managed-prompt-caching).

Excerpt budgeting counts the UTF-8 JSON bytes of each numbered line and its array separators once. It preserves the existing 8 KiB limit, clipping flags and continuation positions. Assurance metrics read each selection once and validate token provenance on both sides of a comparison; invalid baseline telemetry cannot support a token delta.

## Offline regression and assurance interpretation

An isolated offline fixture at `tests/test_context_and_slim.py` exercises context-plan completeness, conditional source decisions, starter and missing-source states, digest freshness, safe retrieval boundaries, and the separation between structural readiness and semantic sufficiency. It also checks the declared manual handoff sequence and certain acceptance/evidence validator failures. Run from the kit root with `python3 tests/test_context_and_slim.py`.

The fixture's result must not be promoted to observed model quality, host-level security enforcement, real-world code correctness, or retrieval-performance improvement. The context assemble is sourced from explicitly selected bindings, not a verified exhaustive repository search; a fresh digest and complete declared bindings cannot guarantee that all relevant dependencies have been included. Live pilot evidence remains separately necessary.

## Source freshness across engineering stages

A readiness assertion must preserve the difference between a declared source being available and the source being semantically sufficient. For a resume or stage handoff, pass explicit previously observed SHA-256 fingerprints to `check --work-id --expected-sources` or use an existing context handoff receipt with `context handoff --resume`. The command rejects missing, changed, unreadable and unsafe project-relative sources. A digest match is scoped to bytes observed by the tool; cross-work relationships and external consumers remain potentially unknown. Source selection must be revisited when changed requirements or newly discovered dependencies alter the intended scope.

## Cross-skill reuse v1 (read-only)

`context reuse --project . --work-id FEAT-001 --skill devflow-engineering-design --request reuse-request.json` plans source reuse for an **explicitly selected** next skill. The request contains an optional prior `handoff` with `source_refs` (each entry has `path`, an explicit **next-skill input** `role`, and an observed `digest`), optional `bindings` (applicability, scoped current paths, and optional exact heading/reference/symbol selector), and `detail_roles`. It never runs the next skill or changes a project file.

The resolver checks each next-skill contract input against the currently accessible source bytes. `REUSE_REFERENCE` means an unchanged source can be pointed to, not that the host has retained the original text. `READ_SECTION` means the next skill needs actual content, `REFRESH` means a source changed and downstream conclusions must be reassessed, `BLOCK` identifies missing/conflicted or unresolved applicable inputs, and `EXCLUDE` requires explicit non-applicability for conditional inputs. A `STRUCTURALLY_READY` plan still has `semantic_sufficiency: NOT_EVALUATED` and is not approval. Source roles are not guessed across skills: the caller must explicitly map the prior artifact into the next contract's roles.

Example request (illustrative path and digest; replace with observed values):

```json
{
  "handoff": {
    "work_id": "FEAT-001",
    "producing_skill": "devflow-engineering-specify",
    "source_refs": [
      {"path":"artifacts/FEAT-001/requirements.md","role":"work_requirements","digest":"UNKNOWN"},
      {"path":"artifacts/FEAT-001/requirements.md","role":"acceptance_criteria","digest":"UNKNOWN"}
    ]
  },
  "bindings": {
    "architecture_constraints": {"applicable":false,"reason":"Not applicable to scoped work"},
    "existing_code_and_tests": {"applicable":false,"reason":"Greenfield work"}
  },
  "detail_roles": ["acceptance_criteria"]
}
```

`UNKNOWN` digests force a fresh targeted read, not reuse. Use observed SHA-256 values to enable reference reuse. `retrieval_selectors` can be passed into the existing `context get` command after review; the resolver itself returns metadata and never source bodies. Host prompt caching is independent and remains host/provider-managed and unobserved unless telemetry is supplied. This feature does not persist conversations, source bodies, or a second project knowledge store.


## Derived automatic handoffs and cross-skill context reuse

The repository-native `context handoff --create` utility observes contract-declared output files and records their current SHA-256 digests, without requiring a handwritten handoff JSON request. Its derived receipt is stored under `.corebase-devflow/cache/handoffs/{work_id}/{producing_skill}.json`; it is **not canonical** and may be regenerated or deleted. A producing skill should invoke it after writing its owned output. The runtime cannot automatically detect every end-of-skill event inside Codex/Claude, and creating a receipt never implies approval, test success, or skill completion.

The subsequently selected skill can call `context assemble` with the work ID and producing skill. Explicit, narrowly enumerated role-to-artifact mappings are used for core work requirements, acceptance criteria, design, test specifications and task plans. Other roles remain unresolved until bound by the user/host; conditional applicability is not guessed. The existing source-digest resolver decides `REUSE_REFERENCE`, `READ_SECTION`, `REFRESH`, `BLOCK`, or `EXCLUDE`. A reference reuses identity, not inaccessible model memory; required details must still be retrieved. No automatic next-skill invocation is performed.

### Same-conversation context reuse

The host may retain information in its active conversation but DevFlow has no API to prove which exact excerpts are still present in the model's effective context. Default behavior uses repository-bound references and current digests, never blind model-memory claims. `--host-context-asserted` records an unverified assertion only and does not suppress mandatory retrieval. Source changes, incomplete required inputs and contract conflicts remain blockers.

### Provider prompt caching and cost control

Provider caching is host/API-managed. DevFlow does not own provider KV memory or guarantee cache hits. Keep tool definitions, host instructions and stable skill/engineering policy in consistent order when the host permits it; place changing work IDs, source digests, task facts and retrieved excerpts after stable content. Avoid appending old skill procedures to the next skill: only the current selected skill's instructions and cross-skill artifact references should be supplied. Do not duplicate whole previous-skill prompts. Observe actual host-reported cached input tokens (when exposed) through existing context metrics; never substitute estimated selected-source bytes for provider cache metrics. Cache availability, cache lifetimes and prefix rules are provider/model-specific and should be checked against current host documentation.

### Workflow and trust boundary

1. Explicitly invoke a producing skill; write its authoritative output.
2. Prepare a derived handoff by running `context handoff --create`.
3. Explicitly invoke the consuming skill, then use `context assemble`.
4. Resolve missing roles, changed sources, or needed excerpts; do not treat the receipt as authorization or approval.
5. Persist changes only in the consuming skill's owned canonical artifacts.

This is a **host-guided** automatic procedure, not a background daemon, model tool intercept, or full autonomous handoff system.


### Provider-neutral prompt layout planning

`corebase-devflow context prompt-layout --project . --work-id WORK_ID --skill SELECTED_SKILL` emits an ordered manifest of project rules and **current** skill instructions with digests. These are stability candidates, not a promise that a host can reorder its prompt or create a cache breakpoint. It deliberately excludes earlier skill instructions and task-specific retrieved source bodies. A changed selected skill naturally changes the prefix; the host/provider determines any cache hit. Actual cached token counts must come from host usage data, not this manifest.

## Bounded context assembly from automatic receipts

The selected host can invoke `context assemble` after a producing skill creates a handoff receipt. The operation first resolves the next skill's role bindings using `reuse-auto`, then retrieves only those selected sources through existing section/reference/symbol selectors with digest checks, deduplication and excerpt budgets. A digest match alone is not adequate content for a new reasoning task: the safe assembly path retrieves needed excerpts even for unchanged sources. Choose explicit narrow selectors to reduce repeated material. It does not load previous-skill instructions or store conversation history. If no receipt exists, omit `--from-skill` for fresh contract resolution in the same command. Both modes discover required canonical artifacts and apply the same conditional rules. An existing canonical task plan applies to implementation and verification. An existing canonical gate configuration applies to implementation, verification and release assessment. Resolve scope-dependent roles such as relevant design with an explicit source or justified exclusion. Optional inputs need an explicit source. Receipts supply provenance only for selected sources. A named invalid or missing receipt remains an error; do not invent a receipt or reuse an unobserved digest. The explicit plan/source resolver remains available for custom paths. A source changed after the producing plan must not be recorded as the revision previously relied on. Explicit same-role provenance can be carried forward, but role equivalence is never inferred. Unsupported, stale, ambiguous, missing or partial retrieval requires review. Host-context assertions and provider caching remain advisory; neither overrides required inputs. Selected bytes and duplicate selections are measured locally; exact model tokens/cost require provider/host reporting.

For an applicable canonical task plan, the assembly accepts `--task-id` and uses the existing task-context projection, validates the projected plan digest against the reuse decision and preserves its blockers. It does not dump other task bodies. Missing task selection or unapproved plan state requires review. Explicit current user objectives can resolve the user-input role but do not establish authorization. The same-snapshot regression comparison in `tests/test_workflow_and_check.py` checks required text coverage and selected excerpt bytes; no model input tokens are fabricated.

## Lean runtime transport

Direct batch selection and compact transport extend existing `context get` and presentation functions instead of adding another CLI family. Definitions remain Markdown or canonical YAML; selected reference records contain verbatim bounded text and provenance, not a new persisted JSON artifact. Shared policy selection resolves an explicit filename only within the kit's shared directory. Both fresh and receipt-backed assembly retain the original contract-resolution path. Compact line pairs are a reversible presentation projection, not model-context compaction. Aggregate byte limits apply to merged overlapping ranges as well as new excerpts.

Compatibility: default output schemas and installer paths remain unchanged; clients opt into compact line encoding. No new required dependency or managed runtime file. The separate planning, assembly, resume, evidence and mutation paths retain distinct trust and ownership boundaries. Do not replace a digest check, applicability decision, or independent verification with transport optimization.

The minimum sufficient policy separates entry, execution, authoring and review reads. Exact sections can be reused only when content is available and current; host cache claims cannot waive required inputs.

### Prompt prefix segmentation

The `context prompt-layout` plan separates the project-rule prefix from the current-skill entry and contract via `prefix_segments` in the existing instruction layer. The project segment can remain stable across work items and skill changes; the skill segment changes when the selected skill or its files change. The dynamic work layer follows both. Both selected-skill files are required, and incomplete managed installations fail closed. Consumers of the existing `references` list remain compatible. The segments are advisory: DevFlow does not control host prompt construction, cache hits or removal of prior conversation messages.

### Context budget and shared policy references

Prompt-layout additionally reports `shared_policy_references` in the instruction layer, with stable digests, source byte sizes and a `RELEVANT_SECTIONS_ONLY` load hint. Installed policy digests must match the managed manifest. `context_budget` reports existing retrieval limits and the 2,048-byte skill entry target; no new limit is imposed on mandatory engineering evidence. A budget overrun requires narrower selectors or continuation, not silent omission. These byte counts are not model tokens, and shared policy references do not establish a host cache hit. Existing prefix segments and reference lists remain compatible.
