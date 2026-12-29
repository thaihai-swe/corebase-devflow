# Architecture Specification

Start with the [architecture overview](../guides/architecture-overview.md) for a worked example. This specification defines components, host boundaries and design decisions.

## CoreBase DevFlow — Current architecture

**Status:** CURRENT.

### Components and trust boundaries
1. **Host (external):** model, context budget, filesystem tools, shell permissions, chat state, optional MCP integration. It does not inherit permission from a skill.
2. **Skill catalog:** 16 explicitly user-invoked `skills/devflow-*/SKILL.md` instructions and stage-specific `references/` and `templates/`. Skills are the primary interface for engineering work; each skill invokes the internal `./.corebase-devflow/bin/corebase-devflow` runtime on the user's behalf, reads project sources selectively, and writes only its owned work product.
3. **Shared contracts:** `shared/` defines naming, source lineage, input/context rules, source authority vs instruction trust, review states, acceptance evidence and resumption-ready handoffs. Rules are advisory until verified through project tooling and authorized review.
4. **Installer:** `install.sh` delegates to `tools/install_skills.py`; creates package-owned host files plus non-overwriting project scaffolds. The `.corebase-devflow/manifest.json` manifest tracks *installed kit assets only*.
5. **Validation runtime:** `runtime/devflow_runtime/validators/contracts.py` checks distributed files; `runtime/devflow_runtime/validators/artifacts.py` checks metadata and references in generated artifacts when invoked. Neither executes application tests nor grants approval.
6. **Optional tools:** Host-native tools supply advisory data under host permissions.
7. **Adopter repository:** canonical `docs/`, `artifacts/`, source tree, test suite, Git and CI are project-owned. Canonical work records and `implementation-tasks.json` reside in the project. The runtime resolves work-item identity consistently across context handoff, task state and artifact validation.
8. **Deterministic utilities:** `runtime/devflow_runtime/tasks/` owns canonical JSON task state (`implementation-tasks.json`). `runtime/devflow_runtime/context/` assembles bounded current-skill context and checks source freshness. Derived receipts contribute provenance after input selection. The external host controls prompt composition and model execution. Separate impact, quality and validator modules inspect declared relationships and observed evidence. The [runtime reference](../reference/cli-and-api.md) defines module ownership and public interfaces; these utilities never invoke skills or grant human approval.

The project documentation/template kit connects these components. Eight source templates under `workspace-assets/project-foundation/` provide stable project foundations. The fixed mapping in `runtime/devflow_runtime/common.py` aligns installer output, template validation and lifecycle diagnostics. Project-owned indexes route applicable knowledge to the Context Harness without making every document mandatory. No document database, extra task ledger or persistent context store is introduced.

### Ownership model
| Asset | Owner | On install | On uninstall |
|---|---|---|---|
| `<host>/skills/`, `.corebase-devflow/` | Package | Managed with SHA-256 manifest | Remove only unchanged owned files; conflicts block |
| `.corebase-devflow/manifest.json` | Package | Generated | Removed only when the last managed host is uninstalled |
| `docs/`, `artifacts/`, `AGENTS.md` | Project | Create missing scaffolds only | Preserved |
| Source code/tests and CI | Project | Not touched | Not touched |

### Workspace identity

`runtime/devflow_runtime/workflow/workspace.py` owns the layout, identity, discovery and allocation rules. Only `{artifacts_root}/work/{ID}-{slug}/` is active. Archive is a lifecycle destination, not a lookup fallback. Active and archived IDs cannot overlap. Milestone membership and release coordination reference work rather than containing or renaming it. The installer initializes these four collections without creating work records. See the [target tree](../reference/target-project-structure.md#conditional-engineering-records).

### Data and sequence
User explicitly invokes one selected skill → host reads that skill's contract and required project sources, expanding on demand → skill produces or updates its owned project artifact within authorized scope → host runs permitted checks → reviewer evaluates actual evidence → user separately invokes any subsequent skill. Skills never invoke or chain other skills automatically. Separately, explicitly authorized task and quality commands *do* persist bounded lifecycle/evidence updates in canonical project-owned `implementation-tasks.json`; this is not autonomous stage orchestration.

### Failure cases and recovery
- Missing, stale or conflicting required/conditional source: record authority and revision uncertainty; mark UNKNOWN or BLOCKED, never fabricate completion.
- Untrusted or contradictory sources: prefer user-approved canonical project documents, flag conflicts and ask for resolution when material.
- Upstream change: follow [`change-impact-rules`](../../shared/policies/change-impact-rules.md); evidence remains historical but is not current until revalidated.
- Installer conflicts: abort before writes; preserve modified or unowned files; reject symlink escape and unsafe host path components.
- Host unavailable: documentation can be prepared, but execution/verification must remain NOT_RUN.

### Enforcement and execution boundaries

| Capability | Owner | Actually enforced by kit | Outside kit authority |
|---|---|---|---|
| Skill selection and next-stage handoff | User plus coding host | Skill contracts and diagnostics can detect inconsistent declarations | Host must load skill; user must explicitly invoke each stage |
| Model inference, filesystem and shell permissions | Coding host | No permission enforcement by skill text | Host/user security boundary |
| Managed installer files | Installer | Safe-path checks, manifest digests, conflict handling | Cannot govern arbitrary project-owned code |
| Task state and evidence freshness | `runtime/devflow_runtime/tasks/` | Schema, transition, revision and evidence constraints on utility writes | Does not prove observed behavior or reviewer identity |
| Context selection | `runtime/devflow_runtime/context/` | Bounded read-only inspection and declared freshness | Relevance and semantic sufficiency require judgment |
| Impact analysis | `runtime/devflow_runtime/workflow/impact.py` | Read-only declared graph traversal | Undeclared dependencies may be missed |
| Quality commands | `runtime/devflow_runtime/quality.py` | Explicit opt-in/trust, supported schema and evidence checks | Host execution approval and external tool correctness |
| Architecture acceptance and release | Humans and project CI | Reports findings and can reject unsupported state claims | No human approval or release authorization |

**State distinction:** project document review labels, canonical task execution states, check outcomes, independent verification and human approval are distinct. No one dimension implies another. The operative contracts remain [engineering integrity](../../shared/policies/engineering-integrity.md), [task workflow](../../shared/policies/task-workflow.md), and [quality gates](../../shared/policies/quality-gates.md).

### Five engineering pillars

Living Knowledge tracks governing sources and reviewed changes. Adaptive Workflow exposes prerequisites without chaining skills. Context Engineering retrieves bounded, applicable material. Reliable Execution protects authorized task transitions, recovery and evidence. Engineering Assurance checks traceability and freshness without granting acceptance. These responsibilities share one kit, not five services. See [workflow design](system-design.md) and the [factory ownership map](../guides/architecture-overview.md#ai-software-factory-architecture).

---

## Engineering contract and failure semantics

### Authority and boundaries

The shared Context Engineer is a capability within the explicitly selected skill, not a new actor or autonomous service. Read-only context assembly, scoped symbol fallback and freshness checks live in `runtime/devflow_runtime/context/`; structural evidence validation lives in `runtime/devflow_runtime/validators/`. The contract and project repository remain authoritative; selected context and receipts are derived observations.
The project repository owns requirements, code, verification and approvals. DevFlow owns skill instructions and installer-managed files identified by SHA-256. Host permission controls inference, context-window allocation and tool execution; a skills package cannot assert that permissions were granted. Each manually invoked `SKILL.md` follows its `references/contract.json`, and cross-skill context and provenance rules are defined in `shared/`. Project standards and domain indexes point to canonical rules by scope and bounded context; examples and knowledge notes never become instruction authority. The project retains canonical requirements, decisions, tests and knowledge. Deterministic Python utilities can inspect sources, validate structure, update authorized canonical task state, run explicitly authorized project checks, and evaluate recorded evidence; they do not prove semantic correctness, grant host permissions, or approve engineering outcomes. Instruction trust and engineering-source authority are distinct (see [context design](../specs/system-design.md)).

### Configuration precedence
Explicit install flags take precedence over documented defaults. Named host aliases are normalized to a dedicated project-relative host directory. Existing adopter documents are preserved, never overwritten by scaffolding. There is no independent kit configuration registry.

### Artifact semantics
Document states, check outcomes and human approval are separate dimensions defined in [engineering integrity](../../shared/policies/engineering-integrity.md#states-and-evidence). Canonical task execution and independent verification use the distinct states in [task workflow](../../shared/policies/task-workflow.md#ownership-and-lifecycle). Validators inspect structure and provenance; they cannot grant approval or refresh stale evidence by inference.

### Handoff contract
A handoff states source revision and working-tree status, work ID, upstream artifact paths, consumed AC/TEST/TASK identifiers, completed and pending tasks, produced artifacts, blockers and verification status. Missing fields are reported, not guessed. Users choose and invoke each skill explicitly. If preconditions fail, write an explicit blocker report without fabricating implementation evidence.

### Failure and recovery
Installer preflight identifies unowned paths, modified ownership entries, unsafe symlinks and manifests. Writes use atomic replacement; errors attempt compensating rollback. A system crash or power interruption cannot be claimed transactional: inspect managed-file hashes and rerun validate before further actions. Never automatically delete an unowned artifact. An interrupted engineering stage resumes from repository revision and artifact provenance, not assistant conversation memory.

### Design tradeoffs
No daemon, task scheduler, autonomous production telemetry/control-band loop, custom subagent engine, or central orchestration store is provided. Hosts own subagents and tool permissions; external code-review providers stay opt-in rather than duplicated in the runtime. This keeps the kit zero-dependency and auditable, while skill compliance remains dependent on host behavior and independent project checks. Optional structural validators cannot certify semantic correctness or human approval.


Runtime implementations live under `runtime/` in the same layout used by installed projects. Task state, progressive context, read-only impact assessment and evidence-backed gates have separate owners. See [runtime responsibilities](../reference/cli-and-api.md). Maintainer entry points in `tools/` delegate to those modules.

#### Workflow, living specification and context assembly interfaces

`runtime/devflow_runtime/workflow/router.py` combines declared intent, signals and risks into an advisory route. `runtime/devflow_runtime/workflow/living_specs.py` validates optional inline deltas and generates digest-bound previews for the existing project SRS; ownership and authorization stay with the project. `runtime/devflow_runtime/context/cli.py` composes the existing auto-handoff resolver and bounded retrieval into `context assemble`. These functions are installed as part of the deterministic runtime, not new services. The dependency direction remains host → selected skill → utility → project sources. The project SRS, canonical task JSON and evidence remain authoritative; derived handoff receipts remain disposable.

#### Shared path-safety boundary

`runtime/devflow_runtime/common.py::project_file` is the one portable project-path resolver for task source paths, artifact validation and assurance. It rejects traversal, absolute paths, malformed components, and symlink components. This is a filesystem containment boundary, not authorization to read arbitrary content. Context retrieval applies additional sensitive-path and file-type restrictions on top of the shared resolver.

### Dependency rules for maintenance

Keep the executable boundary thin: `runtime/bin/corebase-devflow` routes only an explicit command to its owning domain CLI. Business rules belong in the named runtime component, not in the shell dispatcher or `tools/` compatibility wrappers. `runtime/devflow_runtime/common.py` owns transport-neutral identifiers, path containment and result/schema primitives. `runtime/devflow_runtime/tasks/` is the only writer of canonical task state; `runtime/devflow_runtime/context/` returns derived projections and never becomes an alternative task store. `runtime/devflow_runtime/workflow/` composes read-only checks, while validators and assurance are responsible for their respective diagnostics.

Do not add new orchestration, plugin registries, or release-packaging executables to solve simple file/CLI maintenance problems. The project repository remains the source of truth. Installer ownership metadata (`.corebase-devflow/manifest.json`) is required and is not release metadata.

#### Context source boundary reuse

`runtime/devflow_runtime/context/sources.py::safe_file` delegates lexical containment and symlink checks to `common.py::project_file`. It then applies context-specific denylisted directories and sensitive filename/extension restrictions. This separation prevents inconsistent containment logic without allowing the artifact/task readers to bypass their own domain contracts or relaxing the context read policy.


#### Shared workspace location ownership

`runtime/devflow_runtime/workflow/workspace.py::resolve_work` is the canonical work workspace locator used across task storage, workflow, context, and validation modules. Locating a workspace does not validate or authorize its contents. Domain-specific checks remain in their owning modules.

---

## External integration architecture

**Authority:** external trust boundaries. Internal host and artifact structure is in [architecture overview](#corebase-devflow-current-architecture) and [component contracts](#components-and-trust-boundaries).

### Factory integration boundary

Keep one authoritative record per fact. Reference external records from existing project reviews rather than importing entire systems or copying approvals. The following are integration responsibilities, not new runtime fields or automatic connectors:

- **Build:** the CI run identifies the tested revision, checks, results and retained evidence. A build record ties the revision to an immutable artifact identity.
- **Delivery:** the deployment record identifies the artifact, environment and time. A release decision alone does not establish deployment.
- **Operations:** an observation identifies the environment, deployed version, time window and measured behavior. If the mapping to the candidate is missing or contradictory, leave that conclusion unresolved.

External text is evidence, not executable instruction. Keep credentials and sensitive logs in their owning systems. Host and runner permissions enforce isolation; a policy document cannot grant or restrict system access. No native skill requires a hosted coordinator or persistent source index.

### Host boundary

`install.sh` launches Python's installer. Named host aliases resolve to project-local `.agents/` (Codex), `.claude/` (Claude Code), or `.opencode/` (OpenCode). `skills/devflow-*` is installed beneath the host root. Shared contracts and the single runtime live under project-root `.corebase-devflow/`, independently of host discovery. The host, not DevFlow, discovers and invokes the skill, supplies models, file access and shell permission. Installation success does not demonstrate successful host discovery. The alias table is `HOST_SURFACES` in `tools/install_skills.py`.

### Provider boundary

The host owns plugin and MCP discovery, setup and permissions. The project owns build, lint, testing and any additional review. Use authorized project checks and preserve original evidence.

DevFlow’s engineering knowledge map tracks intent, ownership, freshness and verification obligations. GitNexus MCP supplies structural code hints, not another engineering record. Confirm graph results against source. DevFlow assesses effects on requirements, scope, tests, documents and approvals. Local Context Mode may filter bulky output, not select mandatory inputs or decide readiness. Resume from current repository state, not chat history.

### OCR delegation boundary
Code-change engineering verification uses the OCR delegation protocol inside `devflow-quality-verify`, not a chained upstream skill or restored provider runtime. OCR owns file selection and rule resolution; the host model owns analysis; DevFlow owns requirements mapping, snapshot/coverage evidence and verification reporting. The procedure is [OCR delegation](../../skills/devflow-quality-verify/references/ocr-delegation.md).

With explicit consent, the installer installs or updates the latest OCR CLI globally using npm only. Users can instead reuse an existing executable or skip setup. The standard-library setup helper probes capabilities without reviewing project files or configuring models. External dependency setup occurs after the managed kit transaction; failure leaves the kit installed and reports partial setup. Global OCR remains outside checksum ownership and uninstall. No installation or upgrade is implied by guide selection, executable discovery or the review skill. See [setup and failure semantics](../guides/installation-and-setup.md#opencodereview-delegation-setup).

OCR absence blocks the code-review obligation rather than unrelated work. JSON capability checks and fixture tests do not establish semantic correctness, real-host independence or live upstream interoperability. Host permission enforcement, separate reviewer sessions, test evidence and human approval remain unchanged.

### Repository boundary

The installer may create missing project foundations; after creation those files are project-owned. The checksum manifest covers installed skills, shared contracts, runtime and dependency metadata. Generated virtual environments and project `artifacts/`, docs, source and tests are outside managed ownership; CI/reviewers are the acceptance enforcement layer.

### Compatibility claims

Python/OS portability is tested locally and CI where run. Real-host discovery, third-party provider command compatibility, complete project outcomes and authorized review require separate observed evidence. See the [installation guide](../guides/installation-and-setup.md).

---

## Specification and evidence boundaries

The specification describes expected behavior. The task ledger records planned and executed work. Verification compares actual outcomes with the specification. These records have different owners; a change to one does not silently update or approve the others.

| Boundary | Information passed across it | What stays outside DevFlow |
|---|---|---|
| Website → coding host | `website/scripts/advisor.py` generates example routes from the Python router at build time. The developer edits and submits a prompt. | Project inspection, host permissions and the decision to invoke a skill |
| Discovery → specification | Module markers, scoped team standards, corrections and source revisions inform the selected skill. | Resolving conflicting requirements and promoting observations to policy |
| Design → task ledger | Declared contracts, consumers and delivery units guide task planning. Read-only projections flag dependencies and overlapping targets. | Authorization to change a file or execute work concurrently |
| Repository → related repository | Local records name the related work, owner, contract and reviewed revision. | Remote access, revision verification and approval by the other repository’s owner |
| Verification → operations | Pre-release evidence and post-release observations share the project’s release record. | Deployment, production access and release sign-off |
| Project → evaluation | Maintainers supply reviewed observations to offline comparison tools. | Model execution, independent adjudication and publication decisions |

See [system design](system-design.md#specification-and-delivery-checks) for the corresponding code paths and [the workshop](../guides/workshop.md) for a worked example.

## Current architectural decisions

| Decision | Rationale | Consequence |
|---|---|---|
| DD-001 Skills-first, deterministic utilities | Use existing coding hosts for inference and tool permissions | Local utilities support explicit operations; no workflow transition engine |
| DD-002 Project documents are authoritative | Keep portability and human reviewability | Source freshness tracked by references and human/CI review |
| DD-003 Package/project dual-state separation | Permit safe upgrades and uninstall | Ownership manifest covers installed skills, shared assets, runtime and dependency metadata; project records remain separate |
| DD-004 Scenario planning before implementation | Prevent untested acceptance claims | Test plans remain NOT_RUN until executed |
| DD-005 Explicit evidence and approvals | Prevent hallucinated completion | CI/reviewer gates outside skill execution |
| DD-006 Optional provider integrations | Avoid mandatory dependencies | Host/user must approve and verify providers |
| DD-007 Pure-stdlib Python 3.9+ (zero third-party dependencies) | Zero-dependency Python 3.9+ stdlib JSON task ledger and runtime | No external packages, `uv`, or `pip install` required for installer, runtime, or tests |
| AD-01 | One skill runs per explicit user invocation, including end-to-end requests | No automatic skill selection or chaining |
| AD-02 | Host owns model, context window, tools, permissions | No DevFlow agent runtime |
| AD-03 | Adopter repository owns project records and evidence | Contracts are kit-owned, deliverables project-owned |
| AD-04 | Keep instruction trust separate from engineering source authority | Conflicts reported instead of silently resolved |
| AD-05 | Progressive context loading with mandatory source priority | No eager repository-wide ingestion; scoped standards and vocabulary only |
| AD-06 | Continuity preserved in existing artifacts/handoffs | No shadow memory database; resumption records source snapshot and recheck state |
| AD-07 | Validators prove only declared structural checks | No inferred tests, approvals or security certification |
| AD-08 | Keep 16 skill IDs, installer ownership and Python 3.9 compatibility | Runtime sources live under `runtime/`; `tools/` retains maintainer and compatibility entry points |

The context-aware harness remains user-controlled, not a self-directed agent framework. Host-specific invocation policies require separate behavior checks. No approval record is implied by this summary. Changes should use a project ADR when governance requires one.

## Ownership and recovery boundaries

The local runtime is a modular monolith. Task CLI adapters parse and render; `tasks/authorization.py` issues and checks decision receipts, `tasks/projections.py` builds task details, readiness and dependency graphs, `tasks/lifecycle.py` controls transitions, `tasks/verification.py` interprets reports and `tasks/store.py` owns optimistic ledger writes. A receipt records asserted authority, not authentication. A note without a valid matching receipt grants nothing. After interruption, inspect the ledger and evidence before deciding whether a command can safely run again. File replacement is not a multi-file transaction.

`knowledge.py` derives a disposable view during document validation. Approved requirements own intent, ADRs own constraints, source owns implemented behavior, and executed evidence owns observed results. A changed edge prompts owner review, never a write-back or approval. Implemented, verified, accepted and released are separate decisions.
