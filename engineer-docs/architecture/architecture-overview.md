# Architecture Overview

DevFlow is a **repo-local engineering assistant support layer**, not a replacement for a coding agent's model loop.

The developer or AI host invokes skills and local CLI commands. Skills provide step-by-step procedures; the Python package provides local checks, context compilation, and bookkeeping. The authoritative repository holds source code, requirements, design, and tests; `.devflow/project.json` holds harness metadata and evidence references.

---

## 1. Subsystems and Ownership

| Subsystem | Primary Python Modules | Architectural Responsibility |
|---|---|---|
| **Skills Registry** | `skills/`, `specharness/registry.py` | Resolves 16 local skill packages, frontmatter metadata, and templates |
| **Context Engine** | `specharness/context_engine.py`, `session.py` | Selects registered sources, checks SHA-256 digests, enforces char budget, and tracks session deltas |
| **Harness Engine** | `specharness/engine.py`, `workspace.py` | Manages tasks, sources, checks, and project JSON persistence with POSIX flock |
| **Workflow Machine** | `specharness/workflow.py`, `governance.py` | Governs task state progression (`SELECTED` through `ACCEPTED`) and approval gates |
| **Traceability Graph** | `specharness/engine.py` | Maintains typed directed dependency edges (`depends_on`, `implements`, etc.), cycle detection, and invalidation |
| **Assurance & Audit** | `specharness/assurance.py` | Captures source-scoped review statements and audits verification gates |
| **Knowledge Engine** | `specharness/knowledge_engine.py` | Manages durable, source-linked project memory records |
| **Installation & Host** | `specharness/installation.py`, `host.py` | Manifest-based file installation, verification, and host root planning |

### Dependency Direction and Tradeoffs
- `__main__.py` dispatches CLI commands to specialized modules.
- `engine.py` is the foundational persistence and data primitive layer; all mutating operations call `engine.locked` and `engine.save`.
- Skills are procedural instructions and never execute code directly or enforce security boundaries.
- **Tradeoffs**:
  - *JSON state*: inspectable and low-dependency, but write contention limits concurrent writers.
  - *Character budget*: deterministic and model-agnostic, but coarser than tokenizer-specific token counts.
  - *Manual source registration*: auditable and explicit, but requires developers/agents to declare dependencies.
  - *Local check runner*: reproducible under trusted shell environments; unsandboxed.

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
