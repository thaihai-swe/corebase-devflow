# System Design Specification

Detailed design for skills, workflows, artifacts, context/knowledge, installation, validation, and host integration. Skill instructions in [`skills/`](../../skills/) and the policies in [`shared/policies/`](../../shared/policies/) stay normative when this specification restates them.

## Skill-system design

**Authority:** architecture-independent specification for skill packaging and behavior. The actual instructions are canonical in [`skills/`](../../skills/).

### Package contract

Each of sixteen folders has exactly one manually invoked `SKILL.md` with matching frontmatter `name`, `references/procedure.md` (including `## Acceptance checklist`), stage-specific templates (`.md` or `.json`) and `references/contract.json` validated against [`shared/schemas/skill-contract.schema.json`](../../shared/schemas/skill-contract.schema.json). The entry file is intentionally concise: **when to use, not to use, responsibility, entry/context, execution, deliverable/review and manual handoff**. Stage-specific decisions and acceptance checklists live in `references/procedure.md` (≤3,072 bytes), not in repeated entry-file boilerplate. Each contract declares `tool_profile` (`read_only | docs_only | diagnostics | code_and_tests`) and `entry_command`. A manually invoked skill may call installed `.corebase-devflow/bin/corebase-devflow context <get|assemble|handoff|metrics>` and `.corebase-devflow/bin/corebase-devflow check --work-id ID` for structural validation. The task command validates field ownership and lifecycle updates against recorded authorization; it does not establish reviewer identity. No Python helper selects a skill, executes another skill, or grants an approval. The supported contract fields are `skill`, `tool_profile`, `entry_command`, `invocation`, `inputs`, `context`, `outputs`, `handoff` and `checks`. The Python stdlib checker implements a documented subset of JSON Schema, not complete JSON Schema draft 2020-12 validation.

Inputs are classified as `required`, `conditional` (human-readable applicability condition) or `optional`; an applicable conditional input must be resolved or blocked. The stage owns each declared output (`owner` equals the skill ID), while `default_path` is advisory when the adopter already has canonical locations. Each context profile declares `bootstrap`, `required`, `on_demand`, `expand_when` and `stop_when`, with required context aligned to contract inputs. New contracts omit `handoff` when shared defaults suffice. Readers default `suggested_next` to an empty list and validate historical suggestions. Routing is available on request only. Contract `checks` require provenance, explicit completion criteria and no invented approval. These are structural constraints; free-text applicability and actual model compliance cannot be inferred by the validator.

Each output template includes stage-specific headings and traceability fields required by its procedure. Record common identity, source, status and evidence fields once; portable handoffs reference those fields and supply only missing continuity details. JSON contracts and JSON task state (`implementation-tasks.json`) remain canonical structured data; Markdown remains canonical for narrative engineering decisions. Do not duplicate canonical records in another serialization. Contract checking verifies package structure, ownership and links. It does not execute skills or prove behavioral reliability.

Skill contracts can list applicable conventions, bounded-domain vocabulary and code exemplars as on-demand inputs; the selected skill loads them only when the user-invoked task and verified project stack warrant them. An unrelated index entry never forces context loading.

### Instruction loading and ownership

`SKILL.md` is the entry and scope boundary; `references/contract.json` defines inputs, outputs and ownership; `references/procedure.md` contains stage-specific work; templates and checklists are used at output and review. The shared workflow contract owns the common entry, handoff and reuse protocol. Read only the relevant section of shared rules, once per invocation where the host permits. Do not load other skills to discover their outputs or reconstruct a handoff. Use the selected contract and current artifact references instead. The six engineering stages share one handoff/assembly procedure rather than duplicating its command examples. Shared integrity rules apply even when a stage procedure does not repeat them. A required role names necessary information, not a mandatory new file; accepted scoped sources can satisfy it. The selected skill still resolves all applicable inputs and checks its own outputs. This is instruction organization, not an enforced model context budget or guaranteed provider cache hit.

### Execution sequence

1. The user explicitly invokes one skill. Read its entry and assemble the contract-governed inputs.
2. Inspect mandatory and applicable conditional sources before on-demand enrichment; record missing, stale or contradictory inputs and working-tree uncertainty.
3. Use `references/procedure.md` to complete only the selected skill's responsibility.
4. Write the owned artifact using the skill's template, preserving established project conventions and IDs.
5. Apply the stage checklist; report blockers and actual evidence status.
6. Handoff work ID, source revision, consumed and produced references, status, blockers and suggested **next manual** stage. Do not auto-invoke it.

### Skill responsibility partitions

| Skills | Outputs |
|---|---|
| `product-discover`, `product-define` | Foundation/profile, observed baseline and product requirements |
| `architecture-design`, `architecture-decision` | System architecture and scoped architecture decisions |
| `planning-roadmap`, `planning-milestone` | Roadmap, milestone scope/dependencies |
| `engineering-investigate`, `engineering-specify`, `engineering-design`, `engineering-tests` | Bug/incident investigation, feature spec, design, positive/negative test scenarios |
| `development-tasks`, `development-implement` | Canonical JSON task plan/specifications, then code and task JSON execution fields with evidence receipts |
| `quality-verify`, `quality-release` | Evidence review and release-readiness recommendation |
| `system-knowledge`, `system-maintain` | Source-linked project memory; separately, DevFlow kit diagnostics |

The `devflow-system-maintain` skill owns **kit maintenance**, not unrequested edits to an adopter's app. There is no automatic invocation router. User/host must select and approve each step. See [skill catalog](../reference/skills.md).

Skill outcomes are covered by repository self-tests and separately by supervised model-behavior evaluations. A deterministic PASS means only that supplied checks succeeded; it cannot establish engineering correctness. Keep feedback in the current work record and let `devflow-system-maintain` propose changes upon manual invocation.

The maintainer inventory derives input roles and instruction footprints directly from contracts, without asserting host loading.

#### Compact skill entry contract

Each `SKILL.md` is limited to 2,048 UTF-8 bytes by package validation. Keep selection, ownership, procedure and output routing local; delegate common invocation rules to the existing shared workflow protocol. This limit applies to the entry, not to the contract, procedure, or required engineering evidence. Read the shared operating section on each invocation and only relevant additional sections. Never omit a mandatory source to satisfy a budget.

---

## Workflow and handoff design

**Authority:** cross-stage data flow, conditional entry requirements, artifact ownership and failure behavior. Stage selection is described in [workflow overview](../guides/workflows.md); canonical handoff fields are in [`shared/policies/workflow-and-handoffs.md`](../../shared/policies/workflow-and-handoffs.md).

Each stage is entered only through a fresh, explicit user invocation. Stage sequences are guidance, not implicit execution authorization; the selected skill must finish with its stage-owned artifact and a suggested next *manual* invocation.

### Stage contract

| Stage | Required input | Owned output | Completion criterion |
|---|---|---|---|
| Specify | User goal, authoritative sources | Standalone requirements.md with linked ACs | Unambiguous scope and acceptance conditions |
| Design | Accepted scoped requirements/ACs; applicable architecture constraints | Design decisions/interfaces | Critical alternatives and constraints addressed |
| Tests | ACs and applicable design | Positive/negative test scenarios | Every applicable AC covered |
| Tasks | Test strategy/acceptance oracles, and applicable scoped design | Canonical task JSON plan and dependencies | Each task points to acceptance, expected evidence and stop conditions |
| Implement | Explicit authorization, bounded scope/AC and planned validation; canonical task JSON when applicable | Code and tests; task JSON execution fields only when task JSON exists | Actual commands/results labeled; unresolved work explicit |
| Verify | ACs, observed implemented revision and available executed evidence | Verification report; task JSON verification fields only when task JSON exists | Current evidence assessed or explicitly unverified; approval remains external |

A small bug fix may reuse existing specifications and design, but must still reproduce the failure, add a regression scenario and collect execution evidence. An architecture change reopens only impacted downstream artifacts. An optional milestone references independent work cycles and ends with integration evidence; it does not own or relocate work folders. Release readiness is independent of milestone completion. Use the shortest safe risk-based flow and create no placeholders for stages not performed. An existing applicable project SRS is conditional input, not an invented prerequisite for specify.

### Resumption / invalidation

Project Git revision + canonical artifact provenance provide continuity, not model conversation history. If requirements or code changed, mark dependent evidence stale, inspect the diff, and restart from the earliest affected stage. The host must report missing sources, unknown approval, or unexecuted checks as blockers/NOT_RUN.

### Cross-stage skill contract reconciliation

The 16 individual `skills/*/references/contract.json` records define the machine-checkable input/output and handoff shape. This table is a navigation aid, not a second authority for those contracts. Where an existing project artifact already supplies the requisite accepted content, reuse it and cite the source rather than creating a duplicate placeholder. A conditional input is required when its stated condition holds; an optional input does not become authoritative through existence alone.

| Skill | Upstream authority or entry source | Output authority | Suggested *manual* continuation |
|---|---|---|---|
| `devflow-product-discover` | Discovery scope, repository snapshot and existing project docs | Project profile and/or discovery observations | Define or specify |
| `devflow-product-define` | Intent and applicable discovery/requirements | Product definition, conditional project SRS | Architecture or roadmap |
| `devflow-architecture-design` | Governing requirements and applicable constraints | System architecture | Decision, roadmap or scoped design |
| `devflow-architecture-decision` | Decision question and governing constraints | Architecture decision | Architecture or scoped design |
| `devflow-planning-roadmap` | Product scope and relevant delivery constraints | Roadmap | Milestone planning |
| `devflow-planning-milestone` | Selected milestone, applicable roadmap and readiness | Milestone plan, conditional allocation | Specify independent work |
| `devflow-engineering-investigate` | Bug symptom/incident and repository state | Bug/incident investigation report (`investigation.md`) | Specify or tests |
| `devflow-engineering-specify` | Work objective, applicable project requirements and observed behavior | Work requirements/AC | Design or tests |
| `devflow-engineering-design` | Work requirements/AC and material constraints | Scoped technical design | Test specification |
| `devflow-engineering-tests` | Acceptance criteria and applicable design | Test specification | Task planning |
| `devflow-development-tasks` | Test specification and applicable design | Canonical task JSON *plan/specification fields* | Implementation |
| `devflow-development-implement` | Explicit authorization, current scope/AC, planned validation; canonical plan where applicable | Code/tests and actual execution evidence; task JSON *execution fields* only if present | Independent verification |
| `devflow-quality-verify` | Acceptance criteria, implemented change and current/available checks | Verification report; conditional task JSON *verification fields* | Release assessment or authorized rework |
| `devflow-quality-release` | Release scope and work verification reports | Release readiness; conditional milestone closure assessment | None automatically |
| `devflow-system-knowledge` | Source-backed finding and topic | Durable source-linked project knowledge | None automatically |
| `devflow-system-maintain` | Explicit kit-maintenance request and installed kit | Kit diagnostics | None automatically |

#### Lightweight implementation route and canonical task authority

A bounded small fix can enter `devflow-development-implement` without creating `implementation-tasks.json` **only** when an existing authoritative scoped task decision supplies objective/AC, permitted paths and exclusions, validation strategy, expected results and stop conditions, and the user explicitly authorizes implementation. Missing acceptance, security, regression or evidence obligations are not waived. If a structured plan is applicable or already canonical, its task JSON is required and its protected fields/lifecycle must be respected. Without task JSON, implementation records the actual code diff and test evidence in the existing work/evidence destination; it does not invent a second runtime ledger.

`devflow-development-tasks` owns task-plan fields, `devflow-development-implement` owns execution fields, `devflow-quality-verify` owns verification fields, and the authorized human owns approvals. Quality-release recommendations do not replace verification, external release authorization or milestone closure approval.

#### Entry and handoff decisions

1. Establish the selected manually invoked skill, bounded work identity and expected project authority. Neither a previous handoff nor an explicit routing result grants authorization.
2. Inspect **required** inputs, determine the applicability of **conditional** inputs, and retrieve optional evidence only when useful. Track source version/dirty state and blockers.
3. If material required evidence is absent, stale, contradictory or unapproved, report `BLOCKED` or `PARTIAL` rather than silently promoting a starter, an old PASS or a generated plan to approval.
4. Produce only owned output and link actual checks. Preserve upstream IDs/decisions; if an input is invalidated, report impact to its owner instead of rewriting it from a downstream skill.
5. Handoff exact path, work ID, source revisions, evidence status, blockers and a *suggestion* for the next separate invocation.

The default routing is in [workflow overview](../guides/workflows.md), [skill selection](../guides/workflows.md), and the normative [manual handoff contract](../../shared/policies/workflow-and-handoffs.md).

### Work item preflight and user control

The read-only `check --work-id` combines canonical artifact structure checks, explicit source fingerprints, and optional impact analysis as a developer convenience. It is not an orchestration stage and does not replace any skill contract. Preflight distinguishes missing artifacts with valid declared omissions from missing artifacts requiring review; both remain absent, not completed. Results must retain `tests_executed=false`, `approval=NOT_EVALUATED`, `state_mutated=false`, and `next_skill_auto_invoked=false`. A reviewer evaluates applicability and source completeness, then explicitly invokes the relevant skill. Rejected or incomplete evidence must not be reported as tested, verified or approved. For high-risk changes, the tool always indicates a separate human/security review dependency.

### Discoverable workflow routes and convergence

`workflow route` recommends at most one manual entry point. With `--work-id`, reuse the resume projection instead of starting new work. Respect recovery and human decisions before recommending a skill. Unknown causes require investigation before implementation. Declared risks add independent review, owner authorization and specific safeguards without prescribing a skill sequence.

At stage boundaries, `check --work-id WORK_ID` combines artifact, declared consistency and requirement-delta diagnostics. Missing stages are meaningful progress findings, not always defects. A structurally checked result is not work readiness, a test run, or release approval. Correct upstream conflicts in their owner's scope; never let convergence rewrite plans or verification history.

---

## Artifact and provenance design

**Authority:** metadata and record structure, with normative definitions in [`shared/policies/artifact-contracts.md`](../../shared/policies/artifact-contracts.md) and [`shared/policies/artifact-contracts.md#traceability-rules`](../../shared/policies/artifact-contracts.md#traceability-rules).

### Authority boundaries

The package mapping of foundation source templates to installed project paths and maintaining workflows is defined exclusively by `runtime/devflow_runtime/common.py` (`PROJECT_DOCUMENTS`). The on-demand artifact locations are governed by [`shared/policies/artifact-contracts.md`](../../shared/policies/artifact-contracts.md). An individual skill's `references/contract.json` governs its own input and output applicability, and its procedure defines the working method; conflicts must be reported and reconciled, not bypassed. `docs/reference/` and this document summarize those sources without replacing them.

Project-owned documents capture actual facts, decisions and approvals. Neither a kit template, artifact index nor context handoff has authority to accept requirements, mark a test PASS or grant a code change. Foundation `Owner:` metadata names the maintaining workflow; project ownership and authorized review remain with the adopter.

### Ownership

The project owns generated records. For all standalone work, use `artifacts/work/{work-id-and-name}/requirements.md`, `technical-design.md`, `test-specification.md`, `implementation-tasks.json`, and `verification-report.md`. Store immutable logs or stable CI evidence references under `artifacts/work/{work-id-and-name}/evidence/` when needed. Project `docs/` contains stable project/product knowledge, conditional project-wide requirements, architecture, shared design, and optional roadmap. Work IDs are independent of milestones; preserve existing IDs. Optional milestone records under `artifacts/milestones/{milestone-id-and-name}/` reference work paths without owning or moving them. Release readiness lives independently under `artifacts/releases/{release-id-and-name}/release-readiness.md`. Standalone specify can create requirements first without inventing an SRS or milestone.

### Required record semantics

The documentation kit is a first-class part of the harness. Its project profile routes facts, product definition owns purpose, applicable SRS owns project requirements, architecture/ADRs own system decisions, and shared design indexes route enduring component designs. Conventions, code design and glossary have separate project-wide scopes. Project maintainers own navigation and standards; work skills reference their applicable sections rather than copying their full content. The product-definition contract includes an explicitly requested applicable SRS as a conditional output, making the existing starter owner explicit.

Optional starters use NOT_STARTED, NOT_APPROVED and source-backed UNKNOWN fields. Required sections are review inputs; conditional sections need applicability reasons. A starter is neither an engineering constraint nor completed work. `PROJECT_DOCUMENTS` maps starter paths. `doctor` checks starter presence for initialized and legacy installations. The default lifecycle pass checks mapped files under `docs/`. Those checks reject accepted placeholders. Work artifact validation also reports unresolved placeholders and unsupported completion claims. These are structural checks, not semantic approval.

The canonical task specification may additionally describe bounded implementation context with verified target paths, task/AC IDs, applicable standards, technology evidence, code examples, exclusions and exact validation commands. Task JSON execution fields hold current progress and source revisions. Optional context evidence can retain source snapshots and excerpt metrics with explicit measurement origin; it must not become a second current progress ledger. Such records do not add a new mandatory PRP document. A work item carries a stable `work_id`, source references (prefer path and revision), relevant upstream IDs (`AC-*`, `TEST-*`, `TASK-*`), status, an accountable author/reviewer when known, current blockers, last review and next handoff. Reuse existing stable project IDs rather than generating a competing scheme. A planned test is NOT_RUN until a host/CI actually executes it; `REVIEWED` documentation is not authorized approval.

### Change rules

Do not overwrite project documents during installation. For engineering edits, inspect existing source, preserve unrelated content and record why each changed artifact is impacted. Keep old evidence as historical but label it stale when source changes; never silently convert stale evidence to PASS. An absent artifact is missing, not an empty placeholder that counts as done.

### Validation limits

`runtime/devflow_runtime/validators/artifacts.py` (invoked via `corebase-devflow check --work-id ID`) performs optional structural checks on selected work IDs and references. It cannot prove the requirements are correct or the code passes tests. See [validation design](#validation-and-verification-utility-design) and [artifact catalog](../reference/artifacts.md).

### Living system requirements and bounded change deltas

The project SRS is the current governing system requirements baseline when applicable; work requirements capture a proposed change and its scoped ACs. Do not reconstruct the current system by concatenating historical work items. The existing brownfield change section may contain one optional `devflow-requirement-delta-json` fence. The normative fields and supported exact-line formats are in the shared artifact contract. No separate delta file or duplicated SRS is required. The preview is bound to the exact SRS digest; an ambiguous ID or changed base requires review. The current runtime supports simple bullets and the default six-column SRS table, not arbitrary multiline Markdown transformations or custom spec formats.

The specify skill prepares a proposal, the impacted engineering stages review dependencies and verify behavior, and the authorized maintainer (or explicitly invoked SRS-maintaining workflow) reconciles the project baseline. Preview never writes the SRS. After independent verification and actual authorization, apply the reviewed changes and retain the original delta, review/evidence references and target digest inside the work record. A matching digest and resulting declarations is a structural observation, not authentication of approval. Later unrelated SRS changes may require historical reconciliation review; never automatically reapply an old delta. Preserve broader design or architecture changes in their respective existing authoritative records.

---

## Context and knowledge design

### Scope and harness ownership

Within each manually invoked skill, the Context Engineer is a shared responsibility, not another agent. It constructs a task-specific context assembly from existing JSON input roles, explicitly supplied source bindings, evidence-backed relevance rationale and a bounded retrieval strategy. The `corebase-devflow context` CLI exposes four verbs (`get`, `assemble`, `handoff`, `metrics`) and never mutates canonical project files, calls models, makes network queries or auto-routes skills (`handoff --create` writes only disposable metadata under `.corebase-devflow/cache/`). `--symbol` provides AST location for Python definitions or a bounded textual fallback that cannot establish cross-file semantics. Source digests and Git state are observations, not model permissions or judgments about correctness.

CoreBase DevFlow defines context requirements, selection and continuity for explicitly invoked skills. The host manages model context window, inference and tool permissions. No independent context service, token-budget controller, autonomous compactor, independent context database, subagent system or shadow task state is introduced. The design adapts the [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook): concise reusable instructions, Git-versioned engineering artifacts, explicit decisions and evidence, and on-demand context. It does not adopt autonomous SDLC chaining or hidden scheduled work.

Repository understanding starts with a selected work ID and its canonical requirements, then retrieves only applicable standards, bounded-domain vocabulary, and adjacent code/tests. The `docs/engineering/conventions.md` and `glossary.md` indexes are navigational; verified entries link to canonical source paths and status, and irrelevant or conflicting entries are not automatically applied. Technology-dependent references need existing repository evidence before use. Implementation tasks carry bounded relevant examples (ideally 1–3 verified paths when available) without creating new PRP artifacts.

`AGENTS.md`, the project documentation index and project profile are lightweight routes, not a reason to load all foundation templates. The planner retrieves only bound sources and applicable instructions. A bound NOT_STARTED/STARTER or empty Markdown document cannot resolve an engineering input role. Bounded sources/reference retrieval preserves document status and reports selected placeholders as REVIEW_REQUIRED; a bare request for an unstarted document omits template guidance while retaining digest and blocker. Explicit headings or line ranges remain inspectable, and raw `inspect` behavior is preserved. A meaningful selected section can be retrieved from a DRAFT document without unrelated placeholders; status and digest still do not prove semantic adequacy or approval. See [applicability rules](../../shared/policies/context-selection.md#documentation-routing-and-starter-applicability).

### Bounded section retrieval

The installed context harness accepts exact `--heading`, `--id`, `--symbol`, and `--lines` selectors in `context get`. A heading must match one Markdown heading title exactly: a missing or duplicate heading returns MISSING or AMBIGUOUS, not a guessed section. `reference`, `heading` and `symbol` are mutually exclusive selectors. A `max_context_bytes` limit (default 32,768 bytes of serialized selected line records, allowed 1,024–262,144) limits emitted excerpt content. Exceeding the budget returns PARTIAL and a selector-offset continuation with `mandatory_context_complete: false`; it does not discard required context while claiming readiness. `max_response_bytes` remains the separate total-JSON output bound. These byte counts are **not** model token counts. No heuristic count is represented as observed host token usage.

The `context metrics` command remains the source for observed excerpt-byte counts and caller-provided, explicitly host-reported token data. Before/after context cost assessments must use matching source snapshots and actual host telemetry where available. Safe defaults retain the full source contract, blocker states and provenance. No autonomous compaction, model prompt cache or cross-skill reuse guarantee is introduced here.

### Progressive disclosure

The canonical eight phases are defined in [`shared/policies/context-selection.md`](../../shared/policies/context-selection.md): identify → bootstrap → resolve → inspect → conditional expansion → reconcile → produce → handoff. Required inputs precede exploratory context; conditional sources are required when applicable. Query/code searches must be scoped, and an explicit stop rule prevents unbounded ingestion. Do not let token savings remove mandatory sources. **Context completeness (HC01)** requires every required/applicable conditional input or an explicit blocker. **Context budget guidance (HC05)** favors only relevant source sections and documented expansion/stop rules; model token savings are not automatically claimed.

### Two authority axes

- **Trust/permissions:** host/user authorization outranks untrusted repository content, web pages, log outputs, comments or notes. An artifact reference never authorizes another skill invocation or privileged action.
- **Engineering truth:** approved requirements describe intended behavior, design decisions describe constraints, source describes implementation and executed checks describe observed outcomes. Contradictions are recorded with source identities instead of selecting a winner automatically (**conflict detection, HC02**). Untrusted input must not be promoted into instructions or authorization (**trust boundary, HC04**).

### Structured continuity record (optional inside existing artifact)

Optional `context_assurance` inside the same fenced record declares required roles, inclusion/exclusion decisions with rationales, digest-backed source state, unresolved questions and `READY_AS_DECLARED` or `BLOCKED`. `change_assessment` captures bounded spec deltas and affected edges. `verification_axes` separates specification review from engineering review. These fields remain optional for backwards compatibility. `runtime/devflow_runtime/validators/artifacts.py` checks their structure, local paths, declared role coverage and digest comparisons but cannot validate semantic claims. They are not a new standalone artifact or alternate system of record.

Compact handoff (**HC03**) and an optional portable context manifest (**HC06**) use existing stage artifacts instead of extra files. The following block is accepted by the optional installed artifact validator. It does not introduce a new per-invocation file. Values are illustrative; exact fields are validated by `runtime/devflow_runtime/validators/artifacts.py`.

```devflow-context-json
{
  "work_id": "FEAT-001",
  "producing_skill": "devflow-engineering-design",
  "artifact_path": "artifacts/work/FEAT-001-lifecycle/technical-design.md",
  "output_status": "PARTIAL",
  "evidence_status": "NOT_RUN",
  "working_tree": "UNKNOWN",
  "sources": [{
    "path_or_uri": "artifacts/work/FEAT-001-lifecycle/requirements.md",
    "purpose": "Acceptance criteria",
    "claimed_authority": "requirement",
    "revision_or_digest": "UNKNOWN",
    "observed_state": "UNKNOWN"
  }],
  "input_resolution": {
    "feature_specification": {"state": "RESOLVED", "source_refs": ["artifacts/work/FEAT-001-lifecycle/requirements.md"]},
    "acceptance_criteria": {"state": "RESOLVED", "source_refs": ["artifacts/work/FEAT-001-lifecycle/requirements.md"]},
    "architecture_constraints": {"state": "UNKNOWN", "source_refs": []},
    "existing_code_and_tests": {"state": "NOT_APPLICABLE", "source_refs": []}
  },
  "blockers": ["Architecture constraints require applicability review"]
}
```

The validator verifies declared fields, enumerations, path safety, required/conditional input-resolution entries and local digests when provided. `input_resolution` names every required and conditional input from the selected skill contract; applicable conditional inputs require resolution, and `NOT_APPLICABLE` must not be used for required inputs. `RESOLVED` sources must link to a listed context source or `user-request`. An unresolved input prohibits claiming `DONE_WITH_EVIDENCE`. For legacy inline records without `input_resolution`, the validator emits a warning instead of guessing completeness. It cannot prove a human reviewed a requirement, assert Git cleanliness from untrusted text, or verify remote URLs. `CURRENT_AS_CHECKED` means only the specific observed check, not an evergreen freshness assertion. If an exact SHA-256 is available for a local file, it is verified against the local bytes; a mismatch is reported. A dirty working tree is independent from HEAD. **Context quality checks (HC07)** evaluate declared completeness, invalid provenance and stale local digests offline; behavioral model evaluation remains separate.

Optional resumption metadata can include completed/pending task IDs, one next bounded action, `source_snapshot` revision and working tree, and `recheck_required`. Context measurements distinguish observed selected excerpt bytes/chars and duplicates from host-reported tokens; a missing token reading is `NOT_MEASURED`. Controlled offline benchmark figures compare the same source snapshot and do not establish model accuracy. Tool validation can reject structural false freshness, invalid path/scope and unsupported PASS but cannot prove the semantics of source selection.

### Handoff and compaction boundary

A resumed manual skill should first use source references and observed digests to determine whether a prior handoff is still locally valid; `.corebase-devflow/bin/corebase-devflow context handoff --resume --record ...` is an optional non-mutating preflight. Runtime helpers are installed as manifest-owned allowlisted files, while maintainer-only utilities remain in the source kit. `context get` returns bounded numbered lines (up to 8 KiB serialized per excerpt) from selected sources with best-effort credential redaction; `--symbol` is AST-based for Python and a bounded text fallback elsewhere. `check --work-id` checks declarations and hashes, while `context handoff --resume` performs structural/resumption preflight. `context metrics` measures specified excerpt bytes/chars and duplicates, with model-input token counts recorded only if externally supplied as host telemetry. These checks cannot prove semantic source relevance or prevent all secret exposure. A clean digest plus a dirty/unknown Git state still requires review. Compact summaries must carry blockers and affected requirement/AC IDs forward while leaving host conversation compaction to the host.

Preserve work ID, invoking skill, source lineage/revisions, changed paths, observed checks, blockers and output status in existing stage artifacts. Raw transcripts, secrets and verbose logs are not persisted. The host may compact conversation history but must retain these task-essential facts and canonical pointers.

Host-provided symbol/reference tools remain preferred when available; the current Python helper provides bounded AST and text fallback. Each selected reference should identify its originating path and scope, with inferred relationships clearly distinguished from observed definitions.

### Knowledge promotion

`devflow-system-knowledge` records sourced findings and their supersession; notes cannot override approved requirements, host permissions or system/project instructions. Promotion into binding ADRs or project-wide rules requires authorized owner action.

### Implemented task-aware retrieval

The three levels are integrated into the unchanged eight-phase protocol: Level 1 selects task/scope and contract roles, Level 2 retrieves necessary engineering definitions/code, and Level 3 opens deep evidence only on demand. The complete command and response rules are in [context selection](../../shared/policies/context-selection.md#three-retrieval-levels-within-the-eight-phases).

`runtime/devflow_runtime/context/cli.py` owns CLI argument parsing, dispatch, and presentation. `runtime/devflow_runtime/context/sources.py` owns safe bounded reads, precision redaction, Markdown headings/outlines, polyglot symbol inspection, and slim presentation. `runtime/devflow_runtime/context/tasks_proj.py` projects the canonical task ledger and recorded evidence. All utilities run on pure Python 3.9+ standard library with zero third-party dependencies and introduce no separate service, database, or context ledger.

Plan results retain the existing source-role assurance shape. Engineering retrieval completeness and task readiness are separate fields; a file lookup never certifies semantic sufficiency or implementation authorization. A selected-task fingerprint records the canonical plan metadata, selected task and direct dependency state; unrelated task updates do not force task-wide resets. Undeclared dependencies and broader change impact remain unknown until reviewed.

Optional task handoff metadata contains only `task_id` and the bounded `task_snapshot` reference/fingerprint. Source fingerprints and record provenance remain checked by the existing artifact validator, now resolving registered installed-host contracts as well as source contracts. Detailed check logs and past report snapshots remain under the work item's evidence paths.


Impact analysis reuses canonical task references and source freshness. It returns bounded structural relationships and uncertainty without creating context memory or mutating task state. Gate evaluation consumes canonical checks and referenced evidence. See [impact rules](../../shared/policies/change-impact-rules.md) and [gate contract](../../shared/policies/quality-gates.md).

Within an invocation, task projections and gate freshness checks can share the already validated task plan. They still inspect current source/configuration/evidence bytes. No task projection or freshness cache is persisted. Bounded reads use small chunks while retaining the same limits and oversized-input errors.

Symbol retrieval and its excerpt use one bounded read, so their locations, content and digest describe the same source snapshot. A later invocation reads the source again; no source cache persists. Context planning builds the contract's source-role index once per plan.

The plan and its evidence summary share one validated task selection and one invocation-local source reader. Before reusing that selection for evidence, compare the current canonical task JSON digest; a concurrent change requires review. Material-source fingerprints and engineering excerpts reuse bounded reads but recheck file identity. Resume shares its source reader with task projection and uses that projection's Git snapshot, rather than running the same Git queries again. Metrics split a source once per observed digest for repeated ranges. Installed contracts are bounded, hashed and decoded from the same observed bytes once per host; manifest ownership, host agreement, duplicate-JSON rejection and schema validation remain mandatory. Task writes retain their existing locks, optimistic concurrency and validation.

Instruction files contain reusable rules; work IDs, source hashes and outcomes remain in task-specific data. SKILL.md delegates detailed methods and applicable policy sections without repeating full shared policy. The host determines effective prompt composition and caching. No DevFlow prompt assembler, persistent source cache or provider integration is added. See [cache boundaries and accounting](../../shared/policies/context-selection.md#stable-instructions-and-host-managed-prompt-caching).

Excerpt budgeting counts the UTF-8 JSON bytes of each numbered line and its array separators once. It preserves the existing 8 KiB limit, clipping flags and continuation positions. Context metrics read each selection once and validate token provenance on both sides of a comparison; invalid baseline telemetry cannot support a token delta.

### Offline regression and assurance interpretation

An isolated offline fixture at `tests/test_context_and_slim.py` exercises context-plan completeness, conditional source decisions, starter and missing-source states, digest freshness, safe retrieval boundaries, and the separation between structural readiness and semantic sufficiency. It also checks the declared manual handoff sequence and certain acceptance/evidence validator failures. Run from the kit root with `python3 tests/test_context_and_slim.py`.

The fixture's result must not be promoted to observed model quality, host-level security enforcement, real-world code correctness, or retrieval-performance improvement. The assembled context is sourced from explicitly selected bindings, not a verified exhaustive repository search; a fresh digest and complete declared bindings cannot guarantee that all relevant dependencies have been included. Live pilot evidence remains separately necessary.

### Source freshness across engineering stages

A readiness assertion must preserve the difference between a declared source being available and the source being semantically sufficient. For a resume or stage handoff, pass explicit previously observed SHA-256 fingerprints to `check --work-id --expected-sources` or use an existing context handoff receipt with `context handoff --resume`. The command rejects missing, changed, unreadable and unsafe project-relative sources. A digest match is scoped to bytes observed by the tool; cross-work relationships and external consumers remain potentially unknown. Source selection must be revisited when changed requirements or newly discovered dependencies alter the intended scope.

### Derived automatic handoffs and cross-skill context reuse

The repository-native `context handoff --create` utility observes contract-declared output files and records their current SHA-256 digests, without requiring a handwritten handoff JSON request. Its derived receipt is stored under `.corebase-devflow/cache/handoffs/{work_id}/{producing_skill}.json`; it is **not canonical** and may be regenerated or deleted. A producing skill should invoke it after writing its owned output. The runtime cannot automatically detect every end-of-skill event inside the coding host, and creating a receipt never implies approval, test success, or skill completion.

The subsequently selected skill can call `context assemble` with the work ID and producing skill. Explicit, narrowly enumerated role-to-artifact mappings are used for core work requirements, acceptance criteria, design, test specifications and task plans. Other roles remain unresolved until bound by the user/host; conditional applicability is not guessed. The existing source-digest resolver decides `REUSE_REFERENCE`, `READ_SECTION`, `REFRESH`, `BLOCK`, or `EXCLUDE`. A reference reuses identity, not inaccessible model memory; required details must still be retrieved. No automatic next-skill invocation is performed.

#### Same-conversation context reuse

The host may retain information in its active conversation but DevFlow has no API to prove which exact excerpts are still present in the model's effective context. Default behavior uses repository-bound references and current digests, never blind model-memory claims. `--host-context-asserted` records an unverified assertion only and does not suppress mandatory retrieval. Source changes, incomplete required inputs and contract conflicts remain blockers.

#### Provider prompt caching and cost control

Provider caching is host/API-managed. DevFlow does not own provider KV memory or guarantee cache hits. Keep tool definitions, host instructions and stable skill/engineering policy in consistent order when the host permits it; place changing work IDs, source digests, task facts and retrieved excerpts after stable content. Avoid appending old skill procedures to the next skill: only the current selected skill's instructions and cross-skill artifact references should be supplied. Do not duplicate whole previous-skill prompts. Observe actual host-reported cached input tokens (when exposed) through existing context metrics; never substitute estimated selected-source bytes for provider cache metrics. Cache availability, cache lifetimes and prefix rules are provider/model-specific and should be checked against current host documentation.

#### Workflow and trust boundary

1. Explicitly invoke a producing skill; write its authoritative output.
2. Prepare a derived handoff by running `context handoff --create`.
3. Explicitly invoke the consuming skill, then use `context assemble`.
4. Resolve missing roles, changed sources, or needed excerpts; do not treat the receipt as authorization or approval.
5. Persist changes only in the consuming skill's owned canonical artifacts.

This is a **host-guided** automatic procedure, not a background daemon, model tool intercept, or full autonomous handoff system.


#### Provider-neutral prompt layout planning

Maintainer diagnostic `python3 tools/assess_quality.py --prompt-layout SELECTED_SKILL --project . --work-id WORK_ID` emits an ordered manifest of project rules and **current** skill instructions with digests. These are stability candidates, not a promise that a host can reorder its prompt or create a cache breakpoint. It deliberately excludes earlier skill instructions and task-specific retrieved source bodies. A changed selected skill naturally changes the prefix; the host/provider determines any cache hit. Actual cached token counts must come from host usage data, not this manifest.

### Bounded context assembly from automatic receipts

The selected host can invoke `context assemble` after a producing skill creates a handoff receipt. The operation first resolves the next skill's role bindings using `auto_reuse`, then retrieves only those selected sources through existing section/reference/symbol selectors with digest checks, deduplication and excerpt budgets. A digest match alone is not adequate content for a new reasoning task: the safe assembly path retrieves needed excerpts even for unchanged sources. Choose explicit narrow selectors to reduce repeated material. It does not load previous-skill instructions or store conversation history. If no receipt exists, omit `--from-skill` for fresh contract resolution in the same command. Both modes discover required canonical artifacts and apply the same conditional rules. An existing canonical task plan applies to implementation and verification. An existing canonical gate configuration applies to implementation, verification and release assessment. Resolve scope-dependent roles such as relevant design with an explicit source or justified exclusion. Optional inputs need an explicit source. Receipts supply provenance only for selected sources. A named invalid or missing receipt remains an error; do not invent a receipt or reuse an unobserved digest. The explicit plan/source resolver remains available for custom paths. A source changed after the producing plan must not be recorded as the revision previously relied on. Explicit same-role provenance can be carried forward, but role equivalence is never inferred. Unsupported, stale, ambiguous, missing or partial retrieval requires review. Host-context assertions and provider caching remain advisory; neither overrides required inputs. Selected bytes and duplicate selections are measured locally; exact model tokens/cost require provider/host reporting.

For an applicable canonical task plan, the assembly accepts `--task-id` and uses the existing task-context projection, validates the projected plan digest against the reuse decision and preserves its blockers. It does not dump other task bodies. Missing task selection or unapproved plan state requires review. Explicit current user objectives can resolve the user-input role but do not establish authorization. The same-snapshot regression comparison in `tests/test_workflow_and_check.py` checks required text coverage and selected excerpt bytes; no model input tokens are fabricated.

### Lean runtime transport

Direct batch selection and compact transport extend existing `context get` and presentation functions instead of adding another CLI family. Definitions remain Markdown or canonical task JSON; selected reference records contain verbatim bounded text and provenance, not a new persisted JSON artifact. Shared policy selection resolves an explicit filename only within the kit's shared directory. Both fresh and receipt-backed assembly retain the original contract-resolution path. Compact line pairs are a reversible presentation projection, not model-context compaction. Aggregate byte limits apply to merged overlapping ranges as well as new excerpts.

Compatibility: default output schemas and installer paths remain unchanged; clients opt into compact line encoding. No new required dependency or managed runtime file. The separate planning, assembly, resume, evidence and mutation paths retain distinct trust and ownership boundaries. Do not replace a digest check, applicability decision, or independent verification with transport optimization.

The minimum sufficient policy separates entry, execution, authoring and review reads. Exact sections can be reused only when content is available and current; host cache claims cannot waive required inputs.

#### Prompt prefix segmentation

The maintainer `--prompt-layout` diagnostic separates the project-rule prefix from the current-skill entry via `prefix_segments`. It labels the raw machine contract `RUNTIME_ONLY` in the existing instruction layer. The project segment can remain stable across work items and skill changes; the skill segment changes when the selected skill or its files change. The dynamic work layer follows both. Both selected-skill files are required, and incomplete managed installations fail closed. Consumers of the existing `references` list remain compatible. The segments are advisory: DevFlow does not control host prompt construction, cache hits or removal of prior conversation messages.

#### Context budget and shared policy references

Prompt-layout additionally reports `shared_policy_references` in the instruction layer, with stable digests, source byte sizes and a `RELEVANT_SECTIONS_ONLY` load hint. Installed policy digests must match the managed manifest. `context_budget` reports existing retrieval limits and the 2,048-byte skill entry target; no new limit is imposed on mandatory engineering evidence. A budget overrun requires narrower selectors or continuation, not silent omission. These byte counts are not model tokens, and shared policy references do not establish a host cache hit. Existing prefix segments and reference lists remain compatible.

---

## Installer and package ownership design

**Authority:** technical design derived from [`tools/install_skills.py`](../../tools/install_skills.py); operational commands are in [installation](../guides/installation-and-setup.md).

### Inputs and modes

`install.sh` invokes Python 3.9+ and delegates to `install_skills.py`; flags include `--target` (default `.`), `--host` (default `codex`), and mutually exclusive `--apply` (default), `--dry-run`, `--validate`, `--uninstall`, with project initialization on apply. Aliases: `codex` → `.agents`, `claude` and `claude-code` → `.claude`. Custom host roots must be safe project-relative paths.

### Package ownership

The managed file set separates `<host>/skills/` (host discovery) from one project-root `.corebase-devflow/` (shared context harness, validators, contracts, and launcher). `.corebase-devflow/manifest.json` records SHA-256 ownership for each host and common files; the manifest is not a work-state or approval database. A host uninstall never removes the shared runtime while another managed host depends on it. The launcher dispatches Python 3.9+ read-only inspection, explicit task-state operations, authorized quality checks; it never invokes a skill. Unowned or modified managed paths block changes; project-owned scaffolds remain untouched. Maintainer-only utilities and host policy files removed from the kit are not installed.

### Write semantics and failures

Validate host/manifest paths and preflight conflicts before apply. Write managed files atomically, preserve locally modified files by blocking replacement, and attempt compensation on a caught exception. A per-project lock serializes installer mutations. Apply and upgrade record a pending managed plan before writes; [explicit recovery](../guides/installation-and-setup.md#recover-an-interrupted-install-or-upgrade) requires matching kit bytes and selections. This is not a crash-durable filesystem transaction or a migration of unrelated manifests. Re-run `--validate` after recovery. `--dry-run` must not modify the target.

### Project scaffold

A fresh installation defaults to Foundation (15 documents); Full (26) and Applicable (selected topics) are explicit alternatives. Existing selections persist, with Full as the fallback for pre-selection manifests. The installer creates missing selected folders and copies selected starter files from [`workspace-assets/project-foundation/`](../../workspace-assets/project-foundation/). Source kit `docs/` are **never** installed as kit documentation. Apply and upgrade ensure the four fixed directories under `artifacts_root`: `work/`, `milestones/`, `releases/` and `archive/`. Work records are conditional. Project content remains untouched; migration is explicitly owner-approved, never automatic. See [target project structure](../reference/target-project-structure.md).

`PROJECT_DOCUMENTS` in `runtime/devflow_runtime/common.py` is the sole authoritative package mapping for the starters and their maintaining workflows. Installer output, lifecycle diagnostics and package validation use this mapping. No mapping or document registry is persisted in adopter projects. Foundation links are checked against installed destinations; the source folder is intentionally flat.

When initializing, preserve existing regular files and report brownfield documents. Symlinks under `docs/` suppress scaffolding and require reconciliation. See [installation](../guides/installation-and-setup.md) for managed-file ownership and rollback.

The installer copies the pure-stdlib `runtime/devflow_runtime/` package, POSIX/Windows launchers, shared contracts/schemas, `.corebase-devflow/VERSION`, and `.corebase-devflow/.gitignore`. Zero third-party dependencies or virtual environments are required; plain Python 3.9+ executes all runtime commands offline. Schema and receipt contracts are described in [task workflow](../../shared/policies/task-workflow.md).


Source runtime modules and installed runtime files have identical relative layouts. Maintainer `tools/` compatibility entry points are not installed. Impact and quality entry points are shared across supported hosts. Distribution archive generation is outside the DevFlow runtime and source maintenance tools. The installer-managed ownership manifest remains mandatory for safe update and uninstall operations.

Installation planning hashes each existing managed file once per pass and reuses the comparison for validation. Reinstallation preserves an identical manifest without replacing it. Ownership checks, conflict handling and atomic writes for changed content remain unchanged.

---

## Validation and verification utility design

**Authority:** behavior of local checks. Acceptance obligations are in [requirements](../specs/product-and-requirements.md).

| Tool | Input | Result | Explicit limitation |
|---|---|---|---|
| `python3 -m devflow_runtime.validators.contracts` | Kit Markdown, 16 JSON contracts, install parity, handoff graph, CLI doc parity | Broken links, malformed or mismatched contracts, output owner, budgets, unsupported references | Fixed supported schema subset only; no semantic behavior or live host test |
| `tools/assess_quality.py` | Kit requirement mapping, baseline, skill sections and documented locations | JSON structural PASS/FAIL plus mapping counts; numeric score unset | Cannot infer quality score from structural completeness |
| `corebase-devflow check --work-id ID` | Adopter repository and `--work-id`; 3-tier severities | Local source and scope safety, required headings, traceability, freshness, context records | Never executes declared commands or validates semantic truth |

### Specification and delivery checks

The CLI combines observations from existing records. It does not persist a second workflow state. See the [CLI reference](../reference/cli-and-api.md#specification-readiness-and-planning-coverage) for table formats and findings.

| Operation | Implementation and timing | Interpretation |
|---|---|---|
| `workflow inventory --module PATH` | `workflow/overview.py` inspects known markers under a selected project directory. | Missing markers are not proof of absence. Inspect source before recording a practice. |
| `workflow status` and `workflow improvements` | `workflow/overview.py` groups observations from `workspace_status`. CLI and dashboard share the active-work totals. Improvement proposals refer back to source work and remain local. | A signal is not a diagnosis, a historical rate or a new standard. |
| `workflow plan` | `workflow/router.py` combines router safeguards with current applicability and task edges read from the same ledger projection. | Recompute on change; no queue, skill invocation or authority. See [execution boundary](factory-execution.md). |
| `workflow route --intent …` | `workflow/router.py` combines implied and explicit signals and risk flags. | A starting prompt is a suggestion, not execution authority. |
| `check --work-id ID --spec` | `validators/specification.py` reads current-format work tables. It checks requirement and AC links first, declared NFR targets and design references when applicable, and test rows once the test plan exists. | No test plan means no assertion of test coverage. Legacy layouts retain the ordinary check and manual review. |
| `task parallel-ready` and `workflow status` | `tasks/projections.py` combines dependency readiness, plan approval, active targets and recovery findings. `workflow/status.py` counts a mapped AC as verified only if all its linked tasks have fresh passing reviews. | Unmapped criteria and undeclared shared dependencies are outside these counts. The projection takes no execution lock. |
| `check --release FOLDER [--post-release]` | `validators/release.py` reads the operational evidence table. The second pass adds deployed revision, observed behavior, incidents and knowledge reconciliation. | Missing or unresolved records require review. A recorded pass is not authentication of external evidence. |
| `check --docs --knowledge-map --team TEAM` | `knowledge.py` selects shared and team-tagged records. Scoped correction rows report observed repeats and opportunities; source drift and recurrence require owner review. | Filtering is not access control. Zero opportunities do not demonstrate prevention. |

`tools/spec_study.py` and `tools/evaluate_pilot.py` are maintainer tools, not installed execution gates. The [engineering study](../guides/live-pilot-evaluation.md#engineering-study-and-local-reports) uses paired observations and can generate a local aggregate report. Compare against the original roster before interpreting results.

### Failure reporting

Use PASS only for actually checked conditions; FAIL for observed violations, BLOCKED for unmet prerequisites, and NOT_RUN for work not executed. Warn where a condition is advisory; `--strict` may treat warnings as failure in the artifact validator. Evidence should identify exact command, revision, environment and output. An unresolved mandatory input, stale digest or contradictory source cannot support `DONE_WITH_EVIDENCE`; legacy continuity records without `input_resolution` warn instead of being treated as complete.

### Security invariants

No unexpected network install, unsafe host path, unowned overwrite, implicit third-party command or implicit skill invocation. Validators never execute instructions in contract data. The host/user supplies permissions; CI and reviewers enforce quality. See [non-functional requirements](../specs/product-and-requirements.md).

The read-only, installed `corebase-devflow context` can assemble context, inspect bounded excerpts, locate symbols, validate handoff/resumption, and measure selected excerpts; exit 3 requires review, not automatic continuation. A focused standard-library regression suite lives at `tests/test_context_and_slim.py`. It tests selected context and workflow behaviors, not host execution or semantic correctness.

The read-only `corebase-devflow check` and `corebase-devflow doctor` commands check starter lifecycle states, structural work-ID acceptance references, local manifest integrity, and deterministic evaluation expectations. They do not approve documents or establish semantic correctness.

Structural acceptance-ID checks flag missing references; semantic contradictions such as incompatible numerical requirements require separately cited human or AI-assisted review and cannot be labeled deterministically PASS. Offline output fixtures are not model behavior tests.

Context retrieval and selected engineering preflight behaviors have a focused offline regression suite. Full runtime integration and host-backed engineering verification remain untested.


Project-local file locators across task schemas, artifact validation and assurance share `runtime/devflow_runtime/common.py::project_file`. This enforces relative POSIX-style paths, rejects symlink traversal, and verifies containment without adding context-specific permissions; context retrieval retains its stricter sensitive-source exclusions. Domain validators still decide whether files must exist and which document types may be read.

The task and quality-gate schemas use the same bounded schema-subset interpreter in `runtime/devflow_runtime/common.py`. Domain validators retain ownership, dependency, evidence and authorization rules. Valid structure does not imply PASS or approval. Required project gates constrain independent task verification; see [gate rules](../../shared/policies/quality-gates.md).

Skill contracts also use that interpreter for structural rules from `shared/schemas/skill-contract.schema.json`; `devflow_runtime.validators.contracts` adds identity, ownership, conditional applicability, handoff graph, and parity checks. Malformed shapes return validation findings. Boolean constants reject numeric lookalikes such as `1` for `true`.

Artifact validation and assurance consistency reuse their invocation's validated task plan during verification freshness checks. They still recheck current gate, source and evidence bytes. All runtime modules and task-ledger loading use the Python standard library only. Artifact validation checks requirements from one source snapshot per invocation; no snapshot is persisted.

The kit includes a focused offline context/workflow regression suite. Contract checking and offline kit assessment provide structural validation only; distribution packaging is outside the installed engineering runtime. To validate task, context, installer and host behavior, run explicitly chosen representative scenarios and record their observed outputs, environment and source revision; see the [live pilot guide](../guides/live-pilot-evaluation.md).

### Validation evidence tiers

| Tier | Suitable checks | Permitted conclusion | Not established |
|---|---|---|---|
| T1 — Static documentation | Link checking, contract structure, ownership and requirement mappings | Referenced declarations are structurally consistent | Runtime behavior, skill adherence |
| T2 — Deterministic runtime | Execute installer/utility commands on isolated fixtures, inspect outputs and error codes | Observed local behavior for tested cases | Model behavior, production assurance |
| T3 — Host integration | Explicitly invoke skills in a real supported coding host, capture artifacts and permissions | Observed host integration in tested environment | Universal compatibility or automated governance |
| T4 — Engineering pilot | Independent criteria-based review across representative bug, feature, security-sensitive and resume cases | Observed engineering outcomes, gaps and limitations | Unmeasured performance improvements or approval |

T1 is not a substitute for T2–T4. No tier automatically grants human approval. A scenario that was not run stays `NOT_RUN`; a partially observed case must not be called `PASS`.

### Integrated read-only check --work-id

`runtime/devflow_runtime/validators/check_cli.py` exposes `check --work-id` through the installed launcher. It composes the existing canonical artifact validator, explicit SHA-256 source comparisons, and optional declared change-impact analysis. It does not modify work, infer applicability for absent stages, execute tests, authorize implementation, or approve a release. The output includes `artifact_findings`, `source_checks`, optional `impact`, `blockers`, and unresolved claims. The `STRUCTURALLY_CHECKED` status means that no *preflight blocker* was detected; review artifact warnings and applicability decisions before engineering use. A `REVIEW_REQUIRED` result has exit status 3, CLI usage error has exit status 2, and invalid input has exit status 1. A high-risk preflight always requests human/security review rather than granting approval.

Expected source digests are supplied by the caller in a bounded, local JSON file. They are not a substitute for semantic source-selection judgment. Changes are analyzed from declared IDs/paths and may leave unknown external callers or cross-work dependencies. No persistent invalidation is performed automatically.

### Regression and integration recipe

Run `python -m unittest discover -s tests -q` from the kit root. The source suite includes context/workflow, automatic handoff, and roadmap tests. The roadmap tests cover route escalation, delta preview, table/bullet reconciliation, stale or ambiguous sources, path safety, no automatic approval, bounded assembly and duplicate excerpts. The kit CI recipe performs these offline checks and installer smoke checks on supported Python versions; a configuration is not evidence of a hosted run. For model/host evaluation use a same-snapshot pilot with separately recorded host metrics. Do not convert local source bytes to actual billed tokens.

Roadmap regression coverage also includes selected task projection (without unrelated task bodies), explicit current user objectives without authorization inference, missing requirements convergence, and an actual section-retrieval comparison against the same source snapshot.

---

## Host and optional provider integration design

**Authority:** supported adapter contracts, not a claim of host qualification.

### Skills discovery

The installer resolves host roots and places each `SKILL.md` under `<host>/skills/<skill-name>/`. Each skill reads its bundled procedure/checklist locally; shared rules live at project-root `.corebase-devflow/shared/`, not in the host skill-discovery tree. The host is expected to read them in its own supported skill-loading mechanism. Discovery behavior, user prompts and invocation syntax vary by host; the kit has no generic runtime adapter to normalize them.

### Optional tooling

The host discovers and authorizes optional tools. No DevFlow registry, command proxy or second activation state is needed. Project checks use the same task evidence flow regardless of language.

### OCR delegation
Code-change engineering review in `devflow-quality-verify` requires OCR delegation. `runtime/devflow_runtime/ocr_setup.py` provides consent-based CLI setup and read-only capability probes to the installer; it is not a model runner or review engine. The installed verification procedure directly uses OCR preview/rule JSON, reads diffs with the host tools, accounts for every `(path, status)`, and records freshness, coverage, findings and behavior changes in the existing report. See [OCR trust boundary](architecture.md#ocr-delegation-boundary) and [setup](../guides/installation-and-setup.md#opencodereview-delegation-setup).

### Trust boundary

A skill cannot grant tool permissions. Do not pass untrusted repository strings as executable instructions, and never assume availability proves provider correctness or MCP compatibility. See [integration architecture](../specs/architecture.md) and [optional integrations guide](../guides/installation-and-setup.md).

## Recovery and prerequisite freshness

`workflow resume` derives its view from the work directory and validated ledger. No second checkpoint store is created. Evidence reservations and temporary writes are observable interruption boundaries. Incomplete writes block close and archive. Unlinked logs or archived report/receipt candidates are advisory because independent or historical evidence may have no direct current ledger reference. Never retry a side effect or infer success from a file name. Specification application inspects related work before replacing the target and rechecks proposal and SRS digests just before replacement. The final digest check and replacement share `.corebase-devflow/.devflow-work.lock` with work-ID allocation and updates to omission and delta declarations. Keep this lock file in place. This serializes participating DevFlow writers, not external editors or cross-file transactions.

New dependent reviews include optional `verification.upstream_digest` in the task schema: a digest of the transitive prerequisite IDs, execution revisions and recorded scoped snapshots. A changed baseline invalidates a previously passing review even after the upstream task passes again. Replaying the same archived passing receipt against a changed recorded baseline is rejected. Legacy records without this field still receive live dependency checks but cannot prove historic baseline equality. Upgrade all writers and strict schema readers together before recording new dependent reviews; older closed schemas may reject the field. The field is not a signature or independent approval.

A pending or in-progress task with an unfinished, stale, failed or blocked ancestor is not ready. Explicit blocking remains possible. As before, an implemented prerequisite need not have passed independent review to start dependent implementation; closure still requires current passing reviews. The graph covers declared dependencies only. Revalidate the source after compaction and inspect undeclared impacts separately.


## Cross-workflow engineering integrity

- **Evidence:** `workflow/baseline.py` derives an embedded `devflow-verification-baseline` for ledger-free verification. `workflow/readiness.py` uses one lightweight assessment for next, resume and closure. Historical assessments remain readable but do not imply current evidence. A baseline captures reviewed file bytes, not source discovery, reviewer independence, execution or permission. Structured tasks retain their existing execution and verification snapshots.
- **Routing:** intent, observed scope signals, assurance and safeguards are advisory. Explicit omissions remain separately justified. Reassess when the working assumptions change. No profile executes a skill.
- **Knowledge:** impact records declared direct links and possible downstream effects separately from unknown boundaries. Optional closure reconciliation reports project-wide source drift and conflicting declarations separately from work blockers.
- **Context:** reuse planning hashes each distinct path once per operation, preserving separate prior revisions and decisions. Retrieval and mutation guards remain independent. Slim views label applicable, excluded and unresolved roles. Reference-only export does not register delivery. The benchmark retains a fixed five-stage sample for instruction cost regressions, not routing.
- **Assurance:** path scope is observational, not attribution. Recovery distinguishes linked evidence from unlinked files but never adopts logs or automatically retries a reservation. Pilot review coverage counts recorded outcomes; reviewer independence requires separate evidence.

### Failure corpus

| Failure | Regression location |
|---|---|
| Legacy or duplicate baseline; changed requirement, implementation or log | `tests/test_engineering_integrity.py` |
| Interrupted lightweight check; source-plan drift; risk escalation; unmapped knowledge | `tests/test_engineering_integrity.py` |
| Changed prerequisite; conflicting knowledge; interrupted task; outside-target file | `tests/test_adaptive.py` |
| Stale receipt, conflicting references, oversized response | `tests/test_handoff_views.py` |
| Invalid exit code, duplicate test, unsafe evidence URL | `tests/test_workflow_and_check.py` |

Use `python3 tools/assess_quality.py --offline-suite` for the offline checks. Live accepted-task evaluation is separate; follow the [pilot guide](../guides/live-pilot-evaluation.md).
