# Architecture Overview

DevFlow is a **repository-local AI software development kit**. It manages engineering documents, requirements, context, workflow records, and verification evidence. The coding host owns model invocation, user permissions, shell access, and process isolation.

The developer or AI host invokes skills and local CLI commands. Skills provide procedures. The Python package provides context compilation and local bookkeeping. Project documents remain authoritative; `.devflow/project.json` stores operational records and references.

---

## 1. Subsystems and Ownership

| Subsystem | Primary Python Modules | Architectural Responsibility |
|---|---|---|
| **Skills Registry** | `skills/`, `specharness/registry.py` | Owns skill identifiers and resolves local skill packages |
| **State Primitives** | `specharness/state.py` | Owns project-relative paths, JSON load/save, atomic replacement, locking, and content digests |
| **Context Engine** | `specharness/context_engine.py`, `session.py` | Selects registered sources, checks digests, and tracks session fingerprints |
| **Harness Engine** | `specharness/engine.py`, `workspace.py` | Manages work items, sources, checks, graph links, and acceptance evidence |
| **Workflow Machine** | `specharness/workflow.py`, `governance.py` | Governs task state progression (`SELECTED` through `ACCEPTED`) and approval gates |
| **Traceability Graph** | `specharness/engine.py`, `artifacts.py` | Maintains typed directed dependency edges, cycle detection, and explicit invalidation |
| **Assurance & Audit** | `specharness/assurance.py` | Captures source-scoped review statements and audits verification gates |
| **Knowledge Engine** | `specharness/knowledge_engine.py` | Manages durable, source-linked project memory records |
| **Tool Providers & MCP** | `specharness/providers.py`, `shared/tool-providers-registry.json` | Manages external tool providers, MCP servers, and category dispatch (`review`, `code-intelligence`, `security-scan`, `mcp`) |
| **Installation & Host** | `specharness/installation.py`, `host.py` | Manifest-based file installation, verification, and host root planning |

### Dependency Direction and Tradeoffs
- `__main__.py` dispatches CLI commands to specialized modules.
- `state.py` contains persistence and path primitives. Domain modules use those primitives and own their record behavior.
- `engine.py` re-exports state names used by existing Python callers. New internal imports use `state.py` or `registry.py` directly.
- Skills are procedural instructions and never execute code directly or enforce security boundaries.
- **Tradeoffs**:
  - *JSON state*: inspectable and low-dependency, but write contention limits concurrent writers.
  - *Context budget*: the current `budget_chars` input is measured in encoded bytes, not Unicode characters or model tokens. Keep this limitation visible until its public behavior can be changed safely.
  - *Manual source registration*: auditable and explicit, but requires developers/agents to declare dependencies.
  - *Local check runner*: reproducible under trusted shell environments; unsandboxed.

## Shared record ownership

Project Markdown and JSON records have different owners. Do not copy document bodies into the state file.

| Record | Canonical owner and location | Current state |
|---|---|---|
| Controlled document | Project Markdown; `artifacts` stores path, type, status, and digest | Partial lifecycle integration |
| Requirement and acceptance criterion | Target: stable IDs linked to their source document and delivery records | No requirement-level runtime record |
| Source | `sources` in `.devflow/project.json`; content remains in the project file | Implemented |
| Work item | `tasks` in `.devflow/project.json` | Implemented |
| Relationship | `links` in `.devflow/project.json` | Implemented; explicit invalidation is separate |
| Context | Compiler response is transient; `sessions` stores source fingerprints | No durable full-context snapshot |
| Evidence | `evidence` in `.devflow/project.json` | Implemented for local check records |
| Review decision | `approvals` in `.devflow/project.json` | Self-declared identity; not authenticated |
| Skill invocation | `skill_invocations` in `.devflow/project.json` | Implemented; recovery checkpoints are limited |
| Knowledge | `knowledge` in `.devflow/project.json`, linked to a project source | Implemented |

The state file uses schema version 2 and stores ordinary JSON objects. This refactor does not change the schema, add required keys, or validate unknown record fields. A future requirement registry or durable context snapshot needs its own compatibility decision.

## Known contract gaps

- `engine.context()` and `context_engine.assemble()` are separate context paths with different selection rules.
- `engine.accept()` and `workflow.transition()` are separate acceptance paths.
- Artifact approval and task review records are not one lifecycle.
- The context API names its budget in characters but currently measures encoded byte length.
- The architecture refactor preserves these behaviors. It does not declare them unified.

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
3. `compile` hashes registered sources, verifies freshness, and packs mandatory and ranked optional text up to the character budget.
4. `delta` compares the current session context with prior snapshots to expose added, removed, or changed sources.

### Verification Flow
1. `task` registers a work item with declared verification checks and prerequisites.
2. `run-check` executes an argv command locally, capturing exit code, stdout/stderr, execution duration, and source digests.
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
