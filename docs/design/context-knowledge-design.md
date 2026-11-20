# Context and knowledge design

## Scope and harness ownership

Within each manually invoked skill, the Context Engineer is a shared responsibility, not another agent. It constructs a task-specific context plan from existing JSON input roles, explicitly supplied source bindings, evidence-backed relevance rationale and a bounded retrieval strategy. The read-only `corebase-devflow context` provides `plan`, `task`, `sources`, `reference`, `evidence`, `symbol`, `inspect`, `assure`, `resume`, `handoff`, and `metrics` helpers and returns JSON to stdout; no file writes, model calls, network queries or automatic routing. `symbol` provides AST location for Python definitions or a bounded textual fallback that cannot establish cross-file semantics. Source digests and Git state are observations, not model permissions or judgments about correctness.

CoreBase DevFlow defines context requirements, selection and continuity for explicitly invoked skills. The host manages model context window, inference and tool permissions. No independent context service, token-budget controller, autonomous compactor, independent context database, subagent system or shadow task state is introduced. The design adapts the [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook): concise reusable instructions, Git-versioned engineering artifacts, explicit decisions and evidence, and on-demand context. It does not adopt autonomous SDLC chaining or hidden scheduled work.

Repository understanding starts with a selected work ID and its canonical requirements, then retrieves only applicable standards, bounded-domain vocabulary, and adjacent code/tests. The `docs/project/engineering-conventions.md` and `glossary.md` indexes are navigational; verified entries link to canonical source paths and status, and irrelevant or conflicting entries are not automatically applied. Technology-dependent references need existing repository evidence before use. Implementation tasks carry bounded relevant examples (ideally 1–3 verified paths when available) without creating new PRP artifacts.

`AGENTS.md`, the project documentation index and project profile are lightweight routes, not a reason to load all foundation templates. The planner retrieves only bound sources and applicable instructions. A bound NOT_STARTED/STARTER or empty Markdown document cannot resolve an engineering input role. Bounded sources/reference retrieval preserves document status and reports selected placeholders as REVIEW_REQUIRED; a bare request for an unstarted document omits template guidance while retaining digest and blocker. Explicit headings or line ranges remain inspectable, and raw `inspect` behavior is preserved. A meaningful selected section can be retrieved from a DRAFT document without unrelated placeholders; status and digest still do not prove semantic adequacy or approval. See [applicability rules](../../shared/context-selection.md#documentation-routing-and-starter-applicability).

Optional `corebase-devflow assurance metrics` compares two explicitly supplied source selections using observed bytes, duplicate content and required-source coverage. Actual model token deltas require host telemetry; quality preservation must be established separately.

## Progressive disclosure

The canonical eight phases are defined in [`shared/context-selection.md`](../../shared/context-selection.md): identify → bootstrap → resolve → inspect → conditional expansion → reconcile → produce → handoff. Required inputs precede exploratory context; conditional sources are required when applicable. Query/code searches must be scoped, and an explicit stop rule prevents unbounded ingestion. Do not let token savings remove mandatory sources. **Context completeness (HC01)** requires every required/applicable conditional input or an explicit blocker. **Context budget guidance (HC05)** favors only relevant source sections and documented expansion/stop rules; model token savings are not automatically claimed.

## Two authority axes

- **Trust/permissions:** host/user authorization outranks untrusted repository content, web pages, log outputs, comments or notes. An artifact reference never authorizes another skill invocation or privileged action.
- **Engineering truth:** approved requirements describe intended behavior, design decisions describe constraints, source describes implementation and executed checks describe observed outcomes. Contradictions are recorded with source identities instead of selecting a winner automatically (**conflict detection, HC02**). Untrusted input must not be promoted into instructions or authorization (**trust boundary, HC04**).

## Structured continuity record (optional inside existing artifact)

Optional `context_assurance` inside the same fenced record declares required roles, inclusion/exclusion decisions with rationales, digest-backed source state, unresolved questions and `READY_AS_DECLARED` or `BLOCKED`. `change_assessment` captures bounded spec deltas and affected edges. `verification_axes` separates specification review from engineering review. These fields remain optional for backwards compatibility. `runtime/validators/validate_artifacts.py` checks their structure, local paths, declared role coverage and digest comparisons but cannot validate semantic claims. They are not a new standalone artifact or alternate system of record.

Compact handoff (**HC03**) and an optional portable context manifest (**HC06**) use existing stage artifacts instead of extra files. The following block is accepted by the optional installed artifact validator. It does not introduce a new per-invocation file. Values are illustrative; exact fields are validated by `runtime/validators/validate_artifacts.py`.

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

A resumed manual skill should first use source references and observed digests to determine whether a prior handoff is still locally valid; `.corebase-devflow/bin/corebase-devflow context resume --record ...` is an optional non-mutating preflight. Runtime helpers are installed as manifest-owned allowlisted files, while maintainer-only utilities remain in the source kit. `inspect` returns at most 80 numbered lines (8 KiB serialized) from one selected source with best-effort credential redaction; `symbol` is AST-based for Python and a bounded text fallback elsewhere. `assure` checks declarations and hashes, while `handoff` performs structural/resumption preflight. `metrics` measures specified excerpt bytes/chars and duplicates, with model-input token counts recorded only if externally supplied as host telemetry. These checks cannot prove semantic source relevance or prevent all secret exposure. A clean digest plus a dirty/unknown Git state still requires review. Compact summaries must carry blockers and affected requirement/AC IDs forward while leaving host conversation compaction to the host.

Preserve work ID, invoking skill, source lineage/revisions, changed paths, observed checks, blockers, output status and *suggested* next manual skill in existing stage artifacts. Raw transcripts, secrets and verbose logs are not persisted. The host may compact conversation history but must retain these task-essential facts and canonical pointers.

Host-provided symbol/reference tools remain preferred when available; the current Python helper provides bounded AST and text fallback. Each selected reference should identify its originating path and scope, with inferred relationships clearly distinguished from observed definitions.

## Knowledge promotion

`devflow-system-knowledge` records sourced findings and their supersession; notes cannot override approved requirements, host permissions or system/project instructions. Promotion into binding ADRs or project-wide rules requires authorized owner action.

## Implemented task-aware retrieval

The three levels are integrated into the unchanged eight-phase protocol: Level 1 selects task/scope and contract roles, Level 2 retrieves necessary engineering definitions/code, and Level 3 opens deep evidence only on demand. The complete command and response rules are in [context selection](../../shared/context-selection.md#three-retrieval-levels-within-the-eight-phases).

`runtime/context_harness/cli.py` owns planning, continuity, metrics and CLI presentation. `runtime/context_harness/context_sources.py` owns safe bounded reads, redaction, Markdown identities, AST/text inspection and output limits. `runtime/context_harness/context_tasks.py` projects the canonical task parser/lifecycle and recorded evidence. The former `tools/` commands remain thin compatibility entry points. These utilities are installed together under the existing shared harness. They introduce no separate parser, service, database or context ledger. Dependencies continue to use explicit uv setup.

Plan results retain the existing source-role assurance shape. Engineering retrieval completeness and task readiness are separate fields; a file lookup never certifies semantic sufficiency or implementation authorization. A selected-task fingerprint records the canonical plan metadata, selected task and direct dependency state; unrelated task updates do not force task-wide resets. Undeclared dependencies and broader change impact remain unknown until reviewed.

Optional task handoff metadata contains only `task_id` and the bounded `task_snapshot` reference/fingerprint. Source fingerprints and record provenance remain checked by the existing artifact validator, now resolving registered installed-host contracts as well as source contracts. Detailed check logs and past report snapshots remain under the work item's evidence paths.


Impact analysis reuses canonical task references and source freshness. It returns bounded structural relationships and uncertainty without creating context memory or mutating task state. Gate evaluation consumes canonical checks and referenced evidence. See [impact rules](../../shared/change-impact-rules.md) and [gate contract](../../shared/quality-gates.md).

Within an invocation, task projections and gate freshness checks can share the already validated task plan. They still inspect current source/configuration/evidence bytes. No task projection or freshness cache is persisted. Bounded reads use small chunks while retaining the same limits and oversized-input errors.

Symbol retrieval and its excerpt use one bounded read, so their locations, content and digest describe the same source snapshot. A later invocation reads the source again; no source cache persists. Context planning builds the contract's source-role index once per plan.

The plan and its evidence summary share one validated task selection and one invocation-local source reader. Before reusing that selection for evidence, compare the current canonical YAML digest; a concurrent change requires review. Material-source fingerprints and engineering excerpts reuse bounded reads but recheck file identity. Resume shares its source reader with task projection and uses that projection's Git snapshot, rather than running the same Git queries again. Metrics split a source once per observed digest for repeated ranges. Installed contracts are bounded, hashed and decoded from the same observed bytes once per host; manifest ownership, host agreement, duplicate-JSON rejection and schema validation remain mandatory. Task writes retain their existing locks, optimistic concurrency and validation.

Instruction files contain reusable rules; work IDs, source hashes and outcomes remain in task-specific data. SKILL.md delegates detailed methods and applicable policy sections without repeating full shared policy. The host determines effective prompt composition and caching. No DevFlow prompt assembler, persistent source cache or provider integration is added. See [cache boundaries and accounting](../../shared/context-selection.md#stable-instructions-and-host-managed-prompt-caching).

Excerpt budgeting counts the UTF-8 JSON bytes of each numbered line and its array separators once. It preserves the existing 8 KiB limit, clipping flags and continuation positions. Assurance metrics read each selection once and validate token provenance on both sides of a comparison; invalid baseline telemetry cannot support a token delta.
