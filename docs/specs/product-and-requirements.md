# Product Scope & Requirements Specification

Kit product overview, scope, capabilities, use cases, normative DF-* requirements baseline, and acceptance criteria.

## CoreBase DevFlow — Product purpose and positioning

**Status:** CURRENT — skills-first edition. **Owner:** kit maintainers.

### Purpose
**CoreBase DevFlow — Repository-Native AI Engineering Harness**

CoreBase DevFlow helps AI coding agents understand existing systems, produce testable specifications, implement authorized changes, verify actual outcomes and keep engineering knowledge current throughout the software lifecycle.

A specification connects a user’s intent to observable behavior. Keep it current when that behavior changes. For a small fix, reuse the existing specification and add the missing regression check. For a change spanning services, identify affected consumers, compatibility constraints and owner decisions before implementation. [See one change through all five capabilities](../guides/what-makes-devflow-different.md#five-capabilities-one-change).

### Product identity and positioning

**Engineer software with AI. Not just generate code.**

[Build an AI software factory](../guides/team-adoption.md) with your existing tools. DevFlow connects specifications, authorized changes and verification evidence. Your team controls acceptance and release.

The AI provides intelligence. DevFlow provides engineering discipline. The repository preserves knowledge. Evidence establishes confidence. Humans retain authority.

| Pillar | Question |
|---|---|
| Living Knowledge | What do we know, and is it still correct? |
| Adaptive Workflow | What engineering process does this change require? |
| Context Engineering | What information is necessary right now? |
| Reliable Execution | How do we complete and resume work safely? |
| Engineering Assurance | How do we know the result is correct? |

### Intended users
- Engineers using a supported coding host: Codex (`.agents`), Claude Code (`.claude`), or OpenCode (`.opencode`). A custom host root must be a safe project-relative path.
- Technical leads and reviewers requiring traceable, reviewable artifacts.
- Teams building greenfield products, modifying existing applications, or delivering milestone-driven plans.

### Product principles
1. **Host owns execution:** DevFlow supplies skill instructions, procedures, checklists, templates and optional local utilities; the host supplies the AI model, context, edit tools, shell, permission prompts and available integrations.
2. **Repository is authoritative:** project-owned `docs/`, `artifacts/`, application code, tests and external CI form the durable record. No shadow task database.
3. **Explicit ownership:** one canonical owner per artifact; preserve existing project names and IDs; do not overwrite user-owned project files on installation.
4. **Evidence before status:** planned tests are not run tests; reports must show PASS/FAIL/BLOCKED/NOT_RUN and evidence; only authorized reviewers can approve.
5. **Progressive context:** select the smallest required source set, track freshness and unresolved dependencies, never silently omit mandatory sources.
6. **Minimal runtime:** deterministic canonical task lifecycle, bounded context retrieval, read-only impact analysis and optional evidence-backed checks. There is no independent AI execution loop, autonomous scheduler, automatic approval, hosted service or built-in subagent system.

### Supported features
- 16 focused skills spanning product, architecture, planning, engineering (including bug/incident investigation), development, verification, release assessment and knowledge management.
- Artifact-first standalone work and brownfield modifications, with optional milestone coordination and independent release assessment.
- Risk-based reference flow: specify → design → test scenarios → tasks → implement → verify. Use the shortest safe route; every skill needs a separate explicit manual invocation.
- Project-owned Markdown artifacts with stable IDs, documented source links, handoffs and evidence conventions.
- SHA-256 tracked host skill installation, dry-run, validation, conflict-safe upgrade/uninstall and project-foundation scaffold.
- Optional host-native tools, contract link checks and opt-in artifact metadata/traceability validation.

### Non-features / exclusions
No agent orchestration, real-time workflow tracking, reliable automatic document invalidation, tool sandboxing, enforcement of reviewer authority, code execution service, production deployment, or guaranteed host compatibility. Tooling and skill instructions do not prove engineering correctness. A reviewer or CI must evaluate the actual result.

### Success criteria to evaluate in pilot projects
- Clear artifact source and owner references; no invented approvals.
- Every applicable acceptance criterion links to a reproducible test scenario and verification record.
- Upstream changes produce explicit impact assessments and stale-evidence flags.
- Skills load in supported hosts and do not overwrite project-owned files.
- Reviewed implementation and test evidence can be independently reproduced.

See [current requirements](../specs/product-and-requirements.md), [architecture](../specs/architecture.md), and [validation strategy](../specs/system-design.md).

---

## Product scope and boundaries

**Audience:** Product owners, maintainers and adopting engineering teams. **Authority:** Product scope; specific obligations are in [requirements](../specs/product-and-requirements.md).

### Included

The kit distributes sixteen Markdown skills, each with a procedure, checklist, and template. Shared engineering contracts define project artifact ownership, handoff metadata, source selection, identifiers, change impact, and evidence. An optional Python 3.9+ standard-library installer installs those skills and creates missing project foundations; checks validate package structure and optional generated artifact shape. DevFlow does not silently enable third-party integrations; OCR CLI installation is an explicit consent-based setup option for code-change verification.

### Excluded

DevFlow is not a separate AI runtime, model router, scheduler, workflow daemon, subagent engine, project task database, context compactor, sandbox, managed approval service, deployment platform, or autonomous release controller. Host and CI enforce permission and execution; authorized humans decide approvals. The kit does not provide automatic stale-artifact propagation or guarantee third-party provider compatibility.

### Ownership boundary

- **Kit-owned:** `skills/`, `shared/`, installer tools, and their checksummed copies within the host directory.
- **Project-owned:** application source, tests, `docs/`, `artifacts/`, review decisions, CI configuration, and installer-created starter files.
- **External:** host model, context, shell/file permissions, Git, CI, and external provider services.

New capabilities must have a user need, an accountable contract and measurable acceptance criteria before the catalog expands.

---

## Features and capabilities

**Authority:** Capability catalog. See [product scope](#product-scope-and-boundaries) and [normative requirement IDs](../specs/product-and-requirements.md).

| Feature | Current implementation | Limit |
|---|---|---|
| 16 focused, manually invoked skills | `skills/devflow-*/SKILL.md`, procedure, checklist, template and explicit-only Claude/Codex policy assets | Host/model adherence is not proven by offline checks |
| Structured skill contracts | 16 `references/contract.json` files, shared schema, required/conditional/optional inputs, stage-owned outputs and manual handoff rules | Conditional applicability requires project judgment |
| Scope-adaptive software workflows | Feature, milestone, brownfield, bug fix, decision/change, verification and [advisory activity plans](../guides/factory-operations.md#plan-without-starting-work) | [No automatic phase transition](factory-execution.md) |
| [Factory snapshot](../guides/factory-operations.md) | Group active work by review signal and summarize fresh ledger evidence (DF-ART-02) | Not a measure of acceptance, elapsed time or production behavior |
| Engineering traceability and handoffs | Stable IDs, source refs, stage-owned artifacts, optional inline continuity, evidence state and suggestion-only handoffs | Structural checks cannot prove meaning or authorization |
| Project context and durable knowledge | Progressive context profiles, source-backed standards and domain indexes, scoped code exemplars, source provenance and compact resumption | Context correctness remains subject to source review; no hosted memory or model-level enforcement |
| Context efficiency | Opt-in excerpt measurement, duplicate detection and controlled offline benchmarks | Bytes/chars are not model tokens; effectiveness requires independent evaluation |
| Install/upgrade/uninstall | Manifest with SHA-256 hashes, dry-run/validate, safe conflicts | No migration of legacy managed files |
| Host aliases | Codex `.agents/`, Claude `.claude/`, OpenCode `.opencode/`, custom relative root; [preview layouts](../guides/installation-and-setup.md#preview-host-layouts) for Copilot, Cursor and Kiro | Real host discovery is not independently established |
| Provider integration | Host-native plugin/MCP use; OCR delegation for code-change verification with consent-based CLI setup | No silent installation, OCR model configuration or sandbox |
| Package and artifact checks | Local-link/skill checks and opt-in generated artifact validator | PASS does not imply tests or approval |
| Reproducible distribution | Stable ZIP metadata and filtered caches | Reproducibility depends on unchanged input files |

**Capability lifecycle:** describe each capability as *implemented in code*, *defined as skill guidance*, or *externally dependent*. Avoid suggesting advisory instructions are enforcement mechanisms.


Read-only change intelligence traverses declared work relationships and proposes revalidation; unknown and undeclared dependencies remain review items. Optional project quality gates bind observed execution or host-verified CI evidence to task scope, constrain verification PASS, and preserve independent engineering and human decisions. See [impact rules](../../shared/policies/change-impact-rules.md) and [gate behavior](../../shared/policies/quality-gates.md).

### Specification-driven delivery

- **Understand the change.** The [advisor](../guides/adaptive-work.md#start-with-intent) suggests a first skill from the declared intent, scope and risks. Targeted discovery helps distinguish observed practices from approved constraints.
- **Specify and plan.** Connect requirements to acceptance criteria and test scenarios. Add measurable quality targets, contracts, delivery units and related repository references only where applicable.
- **Deliver and learn.** Review task dependencies and shared targets before starting work. Assess operational readiness separately from post-release observations. Route recurring mistakes to the [appropriate knowledge owner](../guides/living-knowledge.md#from-correction-to-prevention).
- **Measure outcomes.** The [pilot protocol](../guides/live-pilot-evaluation.md) separates first-review specification quality from first-pass delivery. Offline checks do not establish live model performance or a competitive advantage.

---

## Users and use cases

**Primary users:** software developers working through AI coding hosts; technical leads approving contracts; reviewers checking engineering evidence; kit maintainers maintaining skills and installation behavior.

| Use case | Entry | Expected deliverable | Acceptance boundary |
|---|---|---|---|
| Greenfield product | `devflow-product-discover` → define | Project foundations, scope, initial requirements | User confirms product choices |
| Known feature | `devflow-engineering-specify` | AC-linked feature through verification | Actual test evidence, human review |
| Milestone program | `devflow-planning-roadmap` → milestone | Ordered work with explicit dependencies | Optional milestone status depends on referenced work and integration evidence |
| Brownfield change | `devflow-product-discover` | Existing behavior/impact then scoped delivery | Regression and compatibility evidence |
| Targeted bug | `devflow-engineering-investigate` (when unknown) or `devflow-engineering-specify` / `tests` | Root-cause investigation, reproduction, regression test, fix | Previously failing case observed passing |
| Architecture change | `devflow-architecture-decision` | Decision and impacted contracts | Authorized change decision |
| Interrupted work | Inspect current revision and artifacts | Resume from earliest affected stage | Revalidate stale evidence |
| Kit maintenance | `devflow-system-maintain` | Kit diagnostics or targeted repair | Maintainer tests and review |

Representative project prompts are in [practical examples](../guides/cli-cookbook.md). These are examples, not evidence that an external project was executed.

---

## CoreBase DevFlow — Requirements baseline

**Status:** CURRENT DESIGN BASELINE. These requirements govern the kit, not generated application requirements. Implementation checks are recorded by executable tools and external evidence; the traceability map lists current available checks and remaining gaps, not execution results.

| ID | Priority | Requirement | Verification |
|---|---|---|---|
| DF-PROD-01 | MUST | Provide sixteen documented `devflow-*` skills with unique responsibilities and correct referenced files | Package contract check |
| DF-PROD-02 | MUST | Support greenfield, feature-first, milestone-driven and existing-codebase workflows without mandatory waterfall | Workflow review and host pilot |
| DF-PROD-03 | MUST | Specify source-based requirements, observable acceptance criteria and explicit positive/negative test scenarios | Skill review and scenario pilot |
| DF-ART-01 | MUST | Preserve project-owned artifacts; maintain stable identifiers, source references, status and explicit handoff fields | Template and artifact validator checks |
| DF-ART-02 | MUST | Distinguish test plans, executed checks and human approval; never claim a gate passed without supporting evidence | Verification pilot / review |
| DF-ART-03 | SHOULD | Mark affected documents for review when upstream requirements change and record the impact | Change assessment pilot |
| DF-CTX-01 | MUST | Select mandatory sources first and report missing or stale sources; optional sources can be deferred | Skill review and host pilot |
| DF-KNOW-01 | SHOULD | Store durable project knowledge with provenance, review trigger, supersession and data minimization | Knowledge template review |
| DF-INST-01 | MUST | Install managed engineering files and missing project starters by default. Support dry-run, validation and uninstall; never distribute product guides or visualizations to targets or replace existing project documents | Installer unit tests |
| DF-INST-02 | MUST | Track package ownership with checksums; refuse to overwrite unowned or modified files | Ownership and conflict tests |
| DF-INST-03 | MUST | Reject unsafe host paths, traversal and symlink escape | Host safety tests |
| DF-INST-05 | MUST | Offer explicit global installation or update to the latest OCR CLI via npm only, existing-executable checks or skip; never silently install/upgrade, run a review during setup or roll back the kit on dependency failure | OCR setup consent, failure and CLI boundary tests |
| DF-REV-01 | MUST | Require OCR JSON delegation for code-change engineering review; bind comparison, rules, complete per-entry coverage and findings to an independently reviewed snapshot; missing/incomplete delegation blocks the affected review, not unrelated work | Installed skill contract tests plus independent live-host review |
| DF-VAL-01 | MUST | Check package skill structure, local documentation links and stale runtime references | `python3 -m devflow_runtime.validators.contracts` |
| DF-VAL-02 | SHOULD | Offer standalone opt-in inspection of generated artifact metadata and ID mappings with clear warnings vs failures | `corebase-devflow check` and tests |
| DF-PORT-01 | MUST | Installer and all runtime utilities (including canonical JSON task ledger operations) use Python 3.9+ standard library only with zero third-party dependencies | Static review + runtime unit test suite |
| DF-PORT-02 | SHOULD | Document and smoke-test host discovery with real supported hosts | Manual smoke test evidence |
| DF-SEC-01 | MUST | No hidden network access, unsafe auto-execution, secret storage or implicit approval; provider execution requires user/host permission | Code review and pilot |
| DF-REL-01 | MUST | Distribution excludes OS metadata and historical misrepresentations from current entry points | Packaging test and docs checker |
| DF-CON-01 | MUST | Provide 16 structurally valid individual JSON contracts and an explicitly supported schema subset | Contract checker and negative fixtures |
| DF-CON-02 | MUST | Distinguish required, conditional and optional inputs and document applicability | Required and conditional input fixture tests |
| DF-CON-03 | MUST | Require each primary output to be owned by the selected skill | Ownership mismatch fixture |
| DF-CON-04 | MUST | Require user manual invocation for every skill and forbid implicit chaining | Host policy and skill-text regression tests |
| DF-CON-05 | MUST | Require compact resumption-ready handoffs with explicit statuses | Continuity fixture |
| DF-CTX-02 | MUST | Provide bootstrap/required/on-demand context profiles for all 16 skills | Contract context validator |
| DF-CTX-03 | MUST | Report missing or ambiguous required sources before unsupported completion | Missing-source fixture and procedure review |
| DF-CTX-04 | MUST | Require progressive loading with justified expansion and stop rule | Contract profile checks |
| DF-CTX-05 | MUST | Represent provenance, working-tree uncertainty and source freshness honestly | Digest/working-tree fixtures |
| DF-CTX-06 | MUST | Report contradictory intended and observed behavior without silently deciding authority | Conflict state fixture |
| DF-CTX-07 | MUST | Provide compact continuity without transcript storage or hidden memory database | Continuity shape and privacy fixtures |
| DF-CTX-08 | SHOULD | Treat project knowledge as source-backed, supersedable, and non-authoritative | Knowledge guidance and source-field fixture |

| DF-KNOW-02 | MUST | Maintain a scoped, source-backed standards navigation index without promoting unverified entries into authority | Current traceability map; partial proxy or NOT_RUN |
| DF-CON-06 | MUST | Provide bounded implementation inputs linking TASK/AC IDs, governing design, target code, exclusions and verification commands | Current traceability map; partial proxy or NOT_RUN |
| DF-KNOW-03 | MUST | Distinguish source-backed domain terminology, aliases, bounded contexts, conflicting meanings and supersession | Current traceability map; partial proxy or NOT_RUN |
| DF-CTX-09 | MUST | Preserve completed/pending tasks and source snapshot/recheck uncertainty across manual resumption | Current traceability map; partial proxy or NOT_RUN |
| DF-CTX-10 | SHOULD | Report observed excerpt metrics separately from host-reported model input tokens and prohibit guessed savings | Current traceability map; partial proxy or NOT_RUN |
| DF-CTX-11 | MUST | Evaluate context selection with offline positive and adversarial fixtures while preserving required-source coverage | Current traceability map; partial proxy or NOT_RUN |
| DF-CTX-12 | MUST | Only use technology-specific context and verified exemplar sources applicable to the selected task and proven stack | Current traceability map; partial proxy or NOT_RUN |

| DF-CTX-13 | MUST | Make per-skill source-role context assembly explicit, with source selection rationale and a blocker for omitted required inputs | Current traceability map; scoped coverage only |
| DF-CTX-14 | SHOULD | Prefer verified symbol-level source inspection with bounded AST/text fallback; avoid claiming text matches prove semantic references | Current traceability map; scoped coverage only |
| DF-CTX-15 | MUST | Verify declared source roles, inclusion/exclusion rationale, digest freshness and blocked context before claiming completion | Current traceability map; scoped coverage only |
| DF-CTX-16 | MUST | Support read-only resumption against source snapshots without invoking another skill or treating unknown Git state as clean | Current traceability map; scoped coverage only |
| DF-ART-04 | SHOULD | Record specification deltas and affected/unknown dependency edges in existing artifacts without a shadow change store | Current traceability map; scoped coverage only |
| DF-ART-05 | MUST | Initialize the four canonical workspace directories; resolve active work only under `work/{ID}-{slug}/`; reserve archived IDs and never auto-migrate project work | Installer and workspace integrity tests |
| DF-VAL-03 | MUST | Assess specification correctness and engineering correctness separately, requiring evidence for either PASS claim | Current traceability map; scoped coverage only |
| DF-CTX-17 | SHOULD | Benchmark three comparable context-selection strategies with mandatory coverage, precision and token provenance distinguished from byte proxies | Current traceability map; scoped coverage only |
| DF-VAL-04 | SHOULD | Report missing specification sources, AC links and planned test oracles when requested | Traceability matrix; offline proxy |
| DF-VAL-05 | SHOULD | Check declared quality targets, contracts, units and related work references | Traceability matrix; offline proxy |
| DF-PROD-04 | SHOULD | Support scoped inventory and intent-based recommendations without invoking a skill | Traceability matrix; offline proxy |
| DF-KNOW-04 | SHOULD | Project team standards and recurrence evidence without granting authority | Traceability matrix; offline proxy |
| DF-VAL-06 | SHOULD | Review shared targets, pending eligibility and recorded progress without starting tasks | Traceability matrix; offline proxy |
| DF-VAL-07 | SHOULD | Distinguish readiness evidence from post-release observations | Traceability matrix; offline proxy |
| DF-INST-04 | SHOULD | Preserve project-owned settings through preview host lifecycles | Traceability matrix; offline proxy |
| DF-EVAL-01 | SHOULD | Support paired engineering study summaries with source labels and unmatched trials | Traceability matrix; offline proxy |

### Boundary conditions
- Skill behavior is normative guidance; CI and human review are the enforcement boundary.
- The validator checks *structure* and declared references, not truth, performance, code security, or actual approval.
- Historical Python runtime designs are out of scope.
- Existing project-specific requirements and IDs remain the authority inside an adopter project.

### Verification status
No external host compatibility, production effectiveness, or unattended security certification is claimed. Running local package tests alone does not satisfy manual pilot requirements.

---

## Functional behavior grouped by capability

**Authority:** The requirement text and priority in [product-requirements.md](#corebase-devflow-requirements-baseline) are normative. This guide groups those IDs and defines observable behaviors; it does not introduce replacement identifiers.

### Skill catalog, contracts and workflow — DF-PROD-01..03, DF-CON-01..04

The package exposes exactly sixteen named skills with `SKILL.md`, procedure, checklist and output template(s). Workflows can begin from a bounded existing request without compulsory roadmap or milestone work. Standalone specify creates `artifacts/work/{work-id-and-name}/requirements.md`; an applicable existing project SRS is conditional input, not a prerequisite to invent. Independent work IDs are preserved when milestone membership changes. Optional milestone plans reference canonical work paths without owning or moving folders; release readiness is independent. Use the shortest safe risk-based flow and do not scaffold stage placeholders. A feature's scenarios distinguish positive and negative outcomes before implementation. Inspect actual user goals and canonical project sources before creating artifacts. Each skill is manually invoked and has a validated `references/contract.json` specifying required, conditional and optional inputs, owned outputs and handoff requirements. Routing is advisory and requested separately. A general end-to-end instruction never authorizes another skill invocation.

### Artifacts, context and knowledge — DF-ART-01..03, DF-CTX-01..12, DF-KNOW-01..03, DF-CON-05..06

Generated work records stable IDs and source references. Planned scenarios are distinct from executed evidence and authorized approval. Requirement changes trigger a documented impact assessment; project memory contains factual findings, provenance and review triggers. Context selection uses each skill's bootstrap, required and on-demand profile: inspect mandatory sources first, evaluate conditional applicability, expand only for a named need, and stop when evidence is sufficient. Missing, stale, unknown or contradictory sources are reported rather than silently resolved. Preserve source revisions, working-tree uncertainty and compact handoffs within existing project-owned artifacts; project knowledge remains supersedable and cannot override authoritative rules. Optional `devflow-context-json` records are checkable without adding a context database. The project maintains source-pointer indexes of applicable standards (status, scope, canonical location, review trigger) and bounded-domain terminology (aliases, ambiguous meanings, supersession), never replacing canonical rules. Implementation uses task/AC IDs, relevant design and code paths, verified patterns, prohibited edits and permitted verification commands; stack-specific context requires repository evidence. Handoffs may include completed/pending tasks, source snapshot and explicit recheck state. Offline excerpt metrics must distinguish measured bytes/characters from unavailable host tokens, and adversarial source-selection fixtures must reject irrelevant, stale and misleading context.

### Installation and validation — DF-INST-01..03, DF-VAL-01..02

Apply, dry-run, validate and uninstall have distinct effects. Hash ownership prevents accidental takeover or deletion. Standalone validators report contract structure, selected context metadata and artifact references, not truth, skill execution or permission. See [installation design](../specs/system-design.md) and [validation design](../specs/system-design.md).

### Portability and distribution — DF-PORT-01..02, DF-REL-01

Maintainer tools use Python 3.9+ standard library. Host names map to dedicated project-relative destinations; independent discovery remains external. Distribution excludes caches and OS metadata.

See [acceptance criteria](#acceptance-criteria-and-verification-map) for testable normal, negative, and edge paths.


Shared runtime impact assessment must remain read-only and distinguish explicit relationships from uncertainty. Optional project gates must use observed, current evidence, preserve failure/waiver distinctions and constrain unsupported task verification PASS. Neither capability grants approval or invokes a skill. Their operational contracts are [impact rules](../../shared/policies/change-impact-rules.md) and [quality gates](../../shared/policies/quality-gates.md).

---

## Non-functional requirements and constraints

**Authority:** [Canonical requirement baseline](#corebase-devflow-requirements-baseline), especially DF-PORT-01, DF-INST-02/03, DF-SEC-01, DF-ART-02 and DF-REL-01. The criteria below explain how to verify these obligations.

| Attribute | Constraint | Check |
|---|---|---|
| Portability | Python utilities support 3.9+ using the Python standard library only (zero third-party runtime dependencies); canonical task ledger uses stdlib JSON; Markdown skills alone need no Python | Test import and CLI execution under supported interpreters where available |
| Integrity | Unowned/modified managed assets must never be overwritten or uninstalled | Positive and negative manifest regression tests |
| Idempotency | Repeating apply on unchanged inputs must preserve managed hashes and project files | Double-apply fixture |
| Path safety | Reject absolute/traversal/protected host roots and symlink escapes | Temporary-repository negative fixtures |
| Evidence honesty | No PASS from missing, stale or planned execution | Verification templates and validator tests |
| Optionality | Providers disabled by default; no silent downloads or authentication | Installer and host boundary tests |
| Offline operation | Installation and structural checks do not require network; no separate context database, scheduler or agent runtime | Inspect subprocess paths and run disconnected tests |
| Manual invocation | Every skill requires explicit user invocation; handoffs only suggest subsequent skills | Host metadata and skill-text regression tests; live host behavior separately |
| Context efficiency | Benchmarks compare identical source snapshots, preserve 100% required-source coverage and target ≥15% fewer unnecessary excerpt bytes in controlled fixtures; never claim corresponding token reduction without host telemetry | Repeatable fixture and metric provenance checks |
| Scoped knowledge | Only verified standards for matching paths/domains are treated as known; unknown technology stays UNKNOWN and indexes never supersede canonical decisions | Project-index negative fixtures and project knowledge checks |
| Context sufficiency | Required and applicable conditional sources cannot be omitted to save tokens; optional sources load only when justified | Validate 16 context profiles and missing/ambiguous-source fixtures |
| Trust and privacy | Untrusted repository/tool text cannot override host permissions; no secrets, transcripts or irrelevant logs in continuity records | Contract and context-data negative tests; human inspection |
| Provenance honesty | Unknown/dirty working tree, conflicts and source changes are not silently reported as fresh | Optional local digest and conflict fixtures; remote freshness not claimed |
| Maintainability | Internal links, skill packages, documented paths and distribution archive stay consistent | `python3 -m devflow_runtime.validators.contracts`, tests and reproducible ZIP comparison |
| Observability | Every reported check distinguishes PASS, FAIL, BLOCKED, NOT_RUN; record revision and exact evidence when available | Artifact inspection; not a runtime guarantee |

**Security boundary:** repository text and third-party provider output are untrusted data; permissions remain with the host/user. None of these checks certify the host sandbox, enforce model obedience, establish engineering truth or prove external provider correctness. The implementation preserves the 16 stable skill IDs, checksum-owned installation and established adopter paths. Security-sensitive changes require project-specific review.

---

## Acceptance criteria and verification map

**Authority:** [43 active requirement IDs](#corebase-devflow-requirements-baseline). Use [machine-readable ownership mappings](requirements-traceability.json) for the current offline coverage map. Each row describes a concrete check or an explicitly unavailable type of evidence.

| IDs | Positive case | Negative or boundary case | Evidence source |
|---|---|---|---|
| DF-PROD-01 | All sixteen skill packages and links parse | Missing skill, wrong name, missing template/section fails | `python3 -m devflow_runtime.validators.contracts` |
| DF-PROD-02..03 | Documented entry paths and scenario planning | Unscoped request cannot silently become accepted code | Skill review; actual agent outcomes not inferred |
| DF-ART-01 | AC references match test scenarios and owned work ID | Orphan AC, malformed work ID, missing stage detected | `runtime/devflow_runtime/validators/artifacts.py`, `tests/test_context_and_slim.py` |
| DF-ART-02..03 | Report separates plan/result/approval; impact recorded | PASS without evidence, superseded source remains stale | Validator fixtures; human evidence review |
| DF-KNOW-02..03 | Scoped standards and vocabulary indexes link to existing canonical sources and review state | Missing sources, conflicting verified terms and superseded terminology flagged | Current traceability map; partial proxy or NOT_RUN |
| DF-CON-06, DF-CTX-12 | Bounded task context contains TASK/AC, design, relevant code references and verified stack evidence | Unsafe example, mismatched technology, missing design, unsupported PASS rejected | Current traceability map; partial proxy or NOT_RUN |
| DF-CTX-09..11 | Recheck-aware resumption and origin-labeled excerpt metrics, source selection fixture | Dirty/unknown freshness, fabricated tokens, missing required source and unrelated excerpts rejected | Current traceability map; partial proxy or NOT_RUN, controlled benchmark |
| DF-CTX-01, DF-KNOW-01 | Sources and durable finding provenance recorded | Missing/stale source declared, not invented | Skill and template checks; real use unverified |
| DF-INST-01..03 | Fresh install, repeat, validate, uninstall preserve project files | Conflict, unsafe path, malformed manifest block | Installer regression tests |
| DF-VAL-01..02 | Link and artifact structural validators report correctly | Broken link, missing outputs, unknown IDs rejected | Maintainer regression suite |
| DF-PORT-01..02 | Named host paths and all pure-stdlib runtime utilities load on Python 3.9+ with zero third-party dependencies | Unsupported environment or missing interpreter is reported, not assumed | Local path and installed-runtime tests; host discovery not assessed |
| DF-SEC-01 | No implicit external execution in install path | No provider runner; unsafe paths rejected | Installer tests and code review |
| DF-REL-01 | Deterministic clean ZIP generated | Cache/OS metadata excluded; input mutation affects checksum | Packaging tests |
| AC-CON-01 (`DF-CON-01`) | 16 `contract.json` files conform to supported schema subset | Malformed, duplicate or mismatched contracts fail | Contract checker and negative fixtures |
| AC-CON-02 (`DF-CON-02`) | Required/conditional/optional inputs differentiated and applicability documented | Invalid necessity and unjustified applicability fail or block | Contract and input-resolution fixtures |
| AC-CON-03 (`DF-CON-03`) | Output owner equals selected skill; legacy suggestions, if present, name known skills | Foreign owner or unknown suggested next skill rejected | Contract negative fixtures |
| AC-CON-04 (`DF-CON-04`) | Claude/Codex metadata explicitly disallow implicit invocation | Chaining exception or missing metadata rejected | Host policy and skill-text regression tests |
| AC-CTX-01 (`DF-CTX-02`, `DF-CTX-04`) | 16 profiles define bootstrap/required/on-demand and expand/stop behavior | Missing mandatory profile fields rejected | Context contract fixtures |
| AC-CTX-02 (`DF-CTX-03`, `DF-CTX-06`) | Missing/contradictory/stale sources produce non-success states | Unknown sources cannot justify DONE_WITH_EVIDENCE | Input-resolution and conflict fixtures |
| AC-CTX-03 (`DF-CTX-05`, `DF-CTX-07`) | Optional inline continuity parses and verifies declared local digests | Malformed JSON or SHA-256 mismatch fails | Artifact validator and negative fixtures |
| AC-CTX-04 (`DF-CON-05`, `DF-CTX-07`) | Handoff records work, producer, artifact, sources, statuses and blockers; no next skill is required | Missing required fields rejected; next skill never auto-invoked | Continuity fixtures |
| AC-CTX-05 (`DF-CTX-08`) | Project memory cites sources and supersession; has no independent authorization | Unsourced or overriding memory reported | Knowledge procedure and source-field review |
| AC-PORT-01 (`DF-PORT-01`, `DF-INST-01`) | Existing install/validate/uninstall and original suite remain functional | Regression or unsupported interpreter fails relevant gate | Installer and package tests |

**Evidence rule:** a structural pass is not a semantic acceptance or an authorized review. Record test name, environment, revision, expected result, actual result, and remaining gap. `NOT_RUN` is correct when execution was not observed.

| DF-CTX-13..16 | Every required source role accounted for; invalid/stale source selections blocked; AST/text fallback clearly labeled; resumption is read-only | Missing mandatory role, changed SHA-256, scope escape, ambiguous condition and dirty/unknown Git state never silently PASS | Current traceability map; scoped offline coverage, full behavior not established |
| DF-ART-05 | Fresh installs create four empty collections; active IDs resolve only under `work/` | Invalid roots, misplaced items and duplicate or archived identities cannot become active work | Workspace integrity and installer tests |
| DF-ART-04, DF-VAL-03 | Spec deltas track affected edges; specification and engineering review statuses are separate | Unknown edges and PASS without evidence fail | Current traceability map; scoped offline coverage, full behavior not established |

The current roadmap adds explicit route escalation, declared living SRS delta validation, bounded assembly with digest checks, and convergence fixtures in `tests/test_workflow_and_check.py`. This supplements existing requirements and does not replace the independent review/evidence requirements.

## Product boundaries and evaluation

DevFlow connects living knowledge, adaptive workflows, sufficient context, reliable execution and evidence-based assurance. A one-line change can require comprehensive review. Small, well-understood corrections should not require unrelated design artifacts. Preserve explicit skill selection and project ownership. The kit does not own model routing, task databases, hosted orchestration, code indexing, language toolchains, deployment or human acceptance. See [adaptive work](../guides/adaptive-work.md) and [reference scenarios](reference-evaluation.md) for examples and evaluation boundaries.
