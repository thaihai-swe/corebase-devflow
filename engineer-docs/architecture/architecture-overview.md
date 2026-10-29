> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Architecture Overview

DevFlow is a **repository-local AI software development kit**. It manages engineering documents, requirements, context, workflow records, and verification evidence. The coding host owns model invocation, user permissions, shell access, and process isolation.

The developer or AI host invokes skills and local CLI commands. Skills provide procedures. The Python package provides context compilation and local bookkeeping. Project documents remain authoritative; `.devflow/project.json` stores operational records and references.

---

## 1. Subsystems and Ownership

| Subsystem | Primary Python Modules | Architectural Responsibility |
|---|---|---|
| **Skill Contracts** | `skills/`, `specharness/routes.py` | Applies built-in skill contracts and generic contracts for custom skill IDs |
| **State Primitives** | `specharness/state.py` | Owns project-relative paths, JSON load/save, atomic replacement, locking, and content digests |
| **Context Engine** | `specharness/context_engine.py`, `session.py` | Selects registered and foundation sources; checks digests and acknowledged conversation manifests |
| **Harness Engine** | `specharness/engine.py`, `workspace.py` | Manages work items, sources, checks, graph links, and acceptance evidence |
| **Workflow Machine** | `specharness/workflow.py`, `governance.py` | Governs task state progression (`SELECTED` through `ACCEPTED`) and approval gates |
| **Traceability Graph** | `specharness/engine.py`, `artifacts.py`, `coverage.py` | Maintains typed links, explicit trace records, cycle checks, invalidation, and advisory coverage |
| **Assurance & Audit** | `specharness/assurance.py` | Captures source and artifact review snapshots and audits verification gates |
| **Knowledge Engine** | `specharness/knowledge_engine.py` | Manages durable, source-linked project memory records |
| **Tool Providers & MCP** | `specharness/providers.py`, `shared/tool-providers-registry.json` | Manages external tool providers, MCP servers, and category dispatch (`review`, `code-intelligence`, `security-scan`, `mcp`) |
| **Installation & Host** | `specharness/installation.py`, `host.py` | Manifest-based file installation, verification, and host root planning |

### Dependency Direction and Tradeoffs
- `__main__.py` dispatches CLI commands to specialized modules.
- `state.py` contains persistence and path primitives. Domain modules use those primitives and own their record behavior.
- `engine.py` re-exports state names used by existing Python callers. Internal imports use `state.py` or `routes.py` directly.
- Skills are procedural instructions and never execute code directly or enforce security boundaries.
- **Tradeoffs**:
  - *JSON state*: inspectable and low-dependency, but write contention limits concurrent writers.
  - *Context budget*: byte limits are the default. Character limits are explicit. Legacy budget fields remain compatibility aliases. Token counts are estimates.
  - *Manual source registration*: auditable and explicit, but requires developers/agents to declare dependencies.
  - *Local check runner*: reproducible under trusted shell environments; unsandboxed.

## Shared record ownership

Project Markdown and JSON records have different owners. Do not copy document bodies into the state file.

| Record | Canonical owner and location | Current state |
|---|---|---|
| Controlled document | Project Markdown; `artifacts` stores path, type, status, and digest | Recorded specification and design reviews update artifact status atomically |
| Requirement and acceptance criterion | `traces` stores stable IDs, source anchors, and digests | Explicit registration and advisory coverage |
| Source | `sources` in `.devflow/project.json`; content remains in the project file | Implemented |
| Work item | `tasks` in `.devflow/project.json` | Implemented |
| Relationship | `links` in `.devflow/project.json` | Implemented; explicit invalidation is separate |
| Context | Compiler content is transient; `conversation_sessions` stores manifests and delivery acknowledgment | No durable document-body snapshot |
| Evidence | `evidence` and `evidence_runs` in `.devflow/project.json` | Latest lookup plus execution history and declared-input snapshots |
| Review decision | `approvals` in `.devflow/project.json` | Self-declared identity; not authenticated |
| Skill invocation | `skill_invocations` in `.devflow/project.json` | Strict input/output contracts plus session checkpoints |
| Knowledge | `knowledge` in `.devflow/project.json`, linked to a project source | Implemented |

The state file keeps schema version 2. New metadata is additive. Unknown fields survive updates. New tasks use strict_v1; tasks without the policy keep legacy behavior. New record writes validate their declared fields.

## Runtime contracts and remaining limits

- Both context entry points use one compiler. Routes cannot remove strict stage prerequisites.
- Both acceptance entry points use the same evaluator. The final acceptance check and write share one lock.
- Strict tasks complete six stages. Each completion snapshots its inputs and outputs. Reviews cover named artifacts and current required sources.
- Evidence freshness covers declared file patterns, inventory, content, command, and source declarations. It does not prove that every relevant file was declared.
- Conversation reuse requires explicit identity and acknowledgment. New chats and context resets need a full baseline.
- Coverage reports are advisory. Reviewer identity, process isolation, live host behavior, and remote CI results remain external or unverified.

---

## 2. Data and Control Flows

```mermaid
flowchart TD
    CLI[CLI / Host Invocation] --> Ctx[Context Compilation]
    CLI --> Exec[Check Execution: run-check]
    CLI --> Gate[Verification Gate: gate]
    CLI --> Trans[State Transition: transition]
    
    Ctx --> Engine[(.devflow/project.json)]
    Exec --> Engine
    Gate --> Engine
    Trans --> Engine
    
    Change[Upstream Requirement / Source Changed] --> Inval[Invalidation: invalidate]
    Inval --> Engine
    Engine --> Stale[Dependent Tasks Marked Stale]
```

### Context Flow
1. `init` creates `.devflow/project.json`.
2. `source` registers relative file paths, trust classification, content SHA-256, and required task IDs.
3. `compile` hashes registered sources, verifies freshness, and packs mandatory and ranked optional text within the explicit byte or character budget.
4. `delta` compares selected sections with the acknowledged conversation manifest. Compilation alone does not acknowledge delivery.

### Verification Flow
1. `task` registers a work item with declared verification checks and prerequisites.
2. `run-check` executes an argv command locally, capturing exit code, output, duration, required sources, and declared input inventories. Each run has a stable ID.
3. `gate` verifies that all declared checks pass, prerequisite tasks are accepted, reviews are present, and no source is stale or invalidated.
4. `transition` moves the task state forward upon satisfying prerequisite review and check gates.
5. Upstream modifications trigger `invalidate`, which traverses the dependency graph and marks downstream work stale.

### Tool Provider & MCP Flow
1. `provider-list` discovers registered tool providers across `.devflow/providers.json` and `shared/tool-providers-registry.json`.
2. `provider-check` validates that the provider binary is installed and executable.
3. `provider-run` invokes provider actions (`open-code-review`, `gitnexus`, `codebase-memory-mcp`, `ruff`).

---

## 3. Trust Boundaries

- **AI Instructions**: Advisory text (`SKILL.md`, prompts, project notes). Never direct security authorization.
- **Source Inputs**: Project files may contain prompt injections; trust labels are developer metadata, not verified cryptoseals.
- **CLI Caller**: Commands executed with `run-check` run with the current process's local user privileges.
- **Approval Caller**: Recorded reviewer strings (actor, role) are descriptive assertions, not IdP-authenticated tokens.
- **Project Filesystem**: Local state is protected by path validation (`within()`) and POSIX `flock`; multi-tenant isolation requires containerization.
- **Host Boundaries**: Tool permissions, sandbox isolation, and model invocation remain host responsibilities.

---

## 4. Visual Diagrams

Self-contained Mermaid diagrams are located in `architecture/diagrams/`:
- [`system-context.source.md`](diagrams/system-context.source.md) — System context and external boundaries
- [`component-architecture.source.md`](diagrams/component-architecture.source.md) — Subsystem component dependencies
- [`end-to-end-sdlc.source.md`](diagrams/end-to-end-sdlc.source.md) — End-to-end lifecycle flow
- [`lifecycle-state-machine.source.md`](diagrams/lifecycle-state-machine.source.md) — State machine transitions
- [`context-evidence-flow.source.md`](diagrams/context-evidence-flow.source.md) — Context and evidence flow

See also: [Architecture Decisions](decisions.md)

## 5. Read the product as five layers

This section explains one invocation from the user's request to accepted work. Continue with the [skill execution matrices](../guides/skill-catalogue.md#4-how-to-read-the-execution-matrices), [context and memory guide](../guides/context-and-memory.md), and [context cost guide](../guides/context-cost.md).

| Layer | What it owns | What crosses the boundary |
|---|---|---|
| Coding host and user | Request, model, conversation, file tools, execution permissions | User intent, file reads, CLI tool results, code edits |
| Skill package | Procedure, focused references, checklist, template | Instructions that the host or agent reads |
| Context compiler | Source selection, budget checks, reuse manifests | Selected text with paths, trust labels, digests, and omissions |
| Engineering harness | Invocations, stages, artifact checks, reviews, check evidence, acceptance | Structured decisions and operational records |
| Project storage | Canonical documents, code, operational state | Files and JSON metadata |

The layers serve one delivery process. Context prepares the briefing. Skills direct the AI's work. Harness checks constrain recorded progress. The host supplies the AI and tools.

```mermaid
flowchart LR
    U[User request] --> H[AI in coding host]
    S[Skill instructions and templates] --> H
    H -->|CLI tool call| C[Context compiler]
    P[Project docs and code] --> C
    C -->|Selected source text| H
    H -->|Writes| A[Artifacts and code]
    H -->|CLI tool call| G[Harness checks]
    A --> G
    G --> R[Review and acceptance decision]
    G --> D[(Operational JSON)]
    D --> C
```

DevFlow does not run a model API. An agent can run the CLI itself and receive context in its tool result. Manual copying is another option. The skill packages make harness use optional. Merely selecting a skill does not establish that its runtime wrapper ran. Live host delivery has not been verified.

### Three meanings of task

| Term in this product | Meaning | Stored where |
|---|---|---|
| Work item created by `task` | Feature, development step, milestone, or release tracked by the harness | `tasks[id]` |
| Implementation task in a plan | A bounded unit of coding work described by the AI | `implementation-tasks.md` |
| Trace record of kind `implementation_task` | Explicit coverage link to a source heading | `traces[id]` |

These records do not synchronize automatically. The runtime does not parse the task-plan prose into an executable per-task scheduler. The agent follows the plan. Registered work-item prerequisites and graph links support explicit checks and invalidation.

## 6. Storage topology and authority

The following paths describe a consuming project. The package source uses `engineer-docs/` to document DevFlow itself. A consuming project's `docs/` describes that project's software.

```text
project/
  AGENTS.md                         host/project instructions
  docs/00-project/                  project context and conventions
  docs/01-product/                  product sources
  docs/02-requirements/             requirements and milestones
  docs/03-architecture/             architecture and decisions
  docs/05-delivery/                 roadmap and development steps
  docs/07-release-operations/       release assessments
  artifacts/FEAT-001/               six feature delivery documents
    evidence/                      project-owned execution files, if written
  .devflow/
    project.json                   harness state and references
    providers.json                 optional provider registry
    devflow-installations.json     installation ownership records, if installed
    .write.lock                    project writer lock
  .agents/skills/                   example installed skill location
```

The installation root is configurable. This tree does not assert that every path exists after `init`. `init` creates initial state. `workspace-apply` creates missing scaffold files and folders. Artifact registration records a path; it does not create the engineering document.

| State collection | Writer | Reader and purpose |
|---|---|---|
| `tasks` | `task`, transitions, lifecycle, acceptance | Workflow and gate |
| `sources` | `source` | Context, reviews, source freshness |
| `artifacts` | Artifact commands, reviews, skill completion | Ownership, path, status, and digest checks |
| `skill_invocations` | `skill-begin`, `skill-finish` | Started/closed invocation history and stage inputs |
| `approvals` | `approve` | Review freshness and approval transitions |
| `confirmed_checks` | `confirm-check` | Exact check command and input declarations |
| `evidence` | Local checks, provider checks, external claims | Latest result per task and check |
| `evidence_runs` | Execution recorder | Historical locally recorded runs |
| `links`, `traces` | `link`, `trace-register` | Invalidation and advisory coverage |
| `conversation_sessions` | Conversation compile, acknowledgment, checkpoint | Latest acknowledged selection, pending packs, progress |
| `knowledge` | `remember` | Exact-key recall and relevant source-backed findings |

State uses schema value `2`. The loader reads JSON and preserves unknown fields. It is not a complete schema validator. Domain commands validate their inputs. POSIX locks serialize cooperating writers. Atomic replacement protects each state write. These mechanisms do not authorize the caller or lock every project source file.

## 7. Trace one feature through the system

### 7.1 Register the request and its boundaries

The agent or developer creates `FEAT-001`, declares checks, and registers the request source. New tasks receive `strict_v1`, specification/design review requirements, and an empty completed-stage list. `standard` and `comprehensive` retain all six stages. New strict tasks reject `lightweight`.

The source record stores the current file digest. Required source declarations make dependency scope explicit. They do not discover hidden dependencies in arbitrary code.

### 7.2 Begin a skill

For a strict task, `skill-begin` resolves the contract and compiles context. Missing, stale, or oversized required inputs block entry. For a delivery skill, it also checks the current state, earlier completed stages, and active invocations. Only one delivery invocation can be active for that work item.

Entry records an invocation ID and required-input snapshot. Delivery entry can move the work item to its stage entry state. Repeating a stage clears downstream completion snapshots. It does not delete the old engineering documents.

For a legacy task or artifact target, `skill-begin` records the invocation without strict automatic context preparation. Use `compile` separately when context is needed. Current strict checks apply to a task record with `strict_v1`.

### 7.3 Author and register the output

The agent reads the skill procedure, inspects files, and writes the engineering document. The host performs file edits and any tool calls. The artifact registry records the output type, skill owner, work-item association, path, status, and digest.

The runtime uses artifact types rather than filenames alone. An existing project path can be registered with `--path`. The six feature document defaults use the work-item directory. Supporting artifacts use the defaults in artifacts.py (`../../specharness/artifacts.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`).

### 7.4 Finish the skill and review

Strict `skill-finish --status READY` checks unchanged required inputs and source declarations. It rechecks prerequisites, output ownership, output types, nonempty files, required headings, and any supplied handoff. Delivery completion snapshots the output digests and moves to the exit state.

`DRAFT`, `BLOCKED`, and `FAILED` close an invocation without completing its delivery stage. Failed validation does not close it or partially advance state. The runtime checks document structure. The reviewer and AI assess the document's meaning and engineering quality.

Specification and design require separate approval records and approval transitions. Reviews bind current required sources and named artifacts. A changed reviewed document needs review again. The local actor and role remain self-declared.

### 7.5 Run declared checks

The check configuration supplies exact argv and file input patterns. `run-check` snapshots required sources, matching files, and configuration. It runs the command outside the state lock, then revalidates before recording the result.

Each local execution gets a run ID. The latest-result map supports the gate. The history map retains the recorded run. A zero exit code alone is insufficient when declared inputs changed during execution.

Task-scoped providers use the same snapshot mechanism. A provider run outside a declared task does not automatically become acceptance evidence. A required provider must be declared by provider/action on the task. Provider mode alone does not add that acceptance requirement.

### 7.6 Verify and accept

Verification begins in `VERIFYING` and captures the current declared evidence. Completion binds that exact evidence set. New execution records require verification again, even if they pass.

`gate` is read-only. `accept` evaluates the same gate while holding the mutation lock, then records acceptance. The transition to `ACCEPTED` also uses the shared evaluator.

The gate checks prerequisite acceptance, independently recorded passing evidence, current declared inputs/configuration, reviews, required sources, invalidation, all six stages, and their output snapshots. At least one ordinary check must be declared; provider checks alone do not satisfy the current ordinary-check requirement.

## 8. What happens when something changes

| Change | What detects it | Consequence |
|---|---|---|
| Registered required request changes | Context, reviews, execution capture, gate | Stale source; affected controlled work needs review |
| Required artifact changes | Prerequisites and completed-stage snapshots | Later stage entry or acceptance blocks |
| Declared code/test/config file changes | Input inventory and hashes | Recorded check becomes stale |
| Matching input is added, removed, or renamed | Input inventory comparison | Recorded check becomes stale |
| Confirmed command or input declaration changes | Check configuration snapshot | Recorded check becomes stale |
| New check result after verification | Verification evidence fingerprint | Repeat verification |
| File outside declared inputs changes | No check-inventory dependency | Evidence can remain current; declarations must cover relevant files |
| Explicit upstream graph node invalidated | `invalidate` traverses outgoing links | Reached tasks become blocked; registered dependents can become stale |

There is no filesystem watcher. Commands detect changes when they run. Graph invalidation is explicit. Registering a revised source does not automatically repeat downstream skills. Clearing an invalidation flag does not restore old evidence; `acknowledge` clears that task's latest evidence after impact review.

## 9. Coverage, diagnostics, and operating limits

Coverage uses explicitly registered requirements, criteria, implementation tasks, test cases, and graph links. It reports missing links, stale definitions, and absent or stale evidence. It cannot prove that every requirement in free text was registered. It does not alter the acceptance gate.

The [documentation link checker](../../tools/check_contracts.py) is a maintainer tool.

Installation code and host directory planning support local packaging. See the [installation guide](../guides/installation.md) for that interface. Installation, upgrade, and migration verification remain outside the requested implementation validation.

| Question | Current answer |
|---|---|
| Does DevFlow choose or automatically run the next skill? | No. The host/agent chooses and performs the handoff |
| Does it authenticate reviewers? | No. Actor and role strings are local assertions |
| Does it sandbox check commands? | No. Commands run with caller privileges |
| Does a passing check prove every requirement? | No. The declared command and its scope determine what was checked |
| Does a context digest prove the AI understood the text? | No. It records selected/acknowledged content |
| Does the compiler count the entire host prompt? | No. See the [cost guide](../guides/context-cost.md) |
| Are live host behavior and remote CI validated here? | [UNKNOWN]. Local results are recorded separately in [release evidence](../release-operations/release-evidence.md) |
