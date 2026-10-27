# Subsystem Technical Designs

This document defines the technical design, responsibilities, data structures, and contracts for each subsystem in the `specharness` Python package.

---

## 1. Subsystem Index

| Subsystem | Core Python Modules | Primary Interface |
|---|---|---|
| [Skills System](#1-skills-system) | `specharness/registry.py`, `installation.py` | `list_skills()`, `installation.plan()` |
| [Context Engine](#2-context-engine) | `specharness/context_engine.py`, `session.py` | `assemble()`, `compile_delta()` |
| [Workflow & State Machine](#3-workflow-and-state-machine) | `specharness/workflow.py`, `governance.py` | `transition()`, `require_reviews()` |
| [Artifacts & Traceability](#4-artifacts-and-traceability) | `specharness/engine.py`, `artifacts.py` | `add_task()`, `register()`, `link()`, `invalidate()` |
| [Verification & Approvals](#5-verification-and-approvals) | `specharness/engine.py`, `assurance.py` | `run_check()`, `gate()`, `approve()`, `audit()` |
| [Knowledge Engine](#6-knowledge-engine) | `specharness/knowledge_engine.py` | `remember()`, `recall()` |
| [Persistence & Locking](#7-persistence-and-locking) | `specharness/state.py`, `workspace.py` | `load()`, `save()`, `locked()` |
| [Host Integration](#8-host-integration) | `specharness/host.py`, `installation.py` | `host.plan()`, `installation.plan()` |
| [Tool Providers & MCP](#9-tool-providers-and-mcp-registry) | `specharness/providers.py` | `load_registry()`, `execute_action()` |
| [Diagnostics & Health](#10-diagnostics-and-workspace-health) | `specharness/diagnostics.py`, `workspace.py` | `doctor()`, `validate()` |

---

## 2. Common Architectural Contracts

All subsystems adhere to these core invariants:
- **Direct Python Invocation**: CLI commands dispatch directly to library functions without network or IPC overhead.
- **Project JSON Authority**: Durable state lives in `.devflow/project.json` in the target repository root.
- **Fail-Loud Validation**: Public APIs raise `ContractError` on their declared invalid inputs, illegal transitions, cyclic links, or path escapes. The state loader does not validate a full record schema.
- **Unsandboxed Local Execution**: Check commands run with caller privileges; untrusted inputs must be reviewed before execution.
- **Descriptive Identity**: Approval records store actor and role as strings; authentication remains external.

### Shared project records

Project documents are the source of truth for engineering content. `.devflow/project.json` stores operational records and references. Record dictionaries allow additive fields; there is no general schema validator.

| Record | State key or location | Owner | Links and lifecycle |
|---|---|---|---|
| Document | Project Markdown; optional `artifacts` entry | Project owner; registered artifact type names a skill owner | `DRAFT`, `IN_REVIEW`, `APPROVED`, `STALE`, or `SUPERSEDED`; approval integration is partial |
| Requirement | Requirement document; individual record is planned | Product or engineering owner | Target links: parent requirement, acceptance criterion, design, work item, test, evidence |
| Source | `sources[path]` | Project owner registers the source | Trust label, digest, and required work-item IDs |
| Work item | `tasks[id]` | Engineering workflow | Scope, state, prerequisites, checks, approvals, and acceptance flag |
| Relationship | `links[]` | Work-item or artifact operation | `parent`, `child`, and `kind`; invalidation follows explicit graph traversal |
| Context | Transient compiler result; `sessions[key]` stores fingerprints | Context compiler | Current key is session, task, and skill; no full context snapshot ID |
| Evidence | `evidence[target][check]` | Local runner or declared external evidence | Status, command, result, revision, and source digest snapshot |
| Review decision | `approvals[target][stage]` | Named reviewer (self-declared) | Rationale and source snapshot; not identity-authenticated |
| Invocation | `skill_invocations[]` | Host skill procedure and local CLI | Started and terminal status with registered artifact references |
| Knowledge | `knowledge[key]` | Named contributor | Finding, source path, source digest, and freshness status |

Schema version 2 remains unchanged in this refactor. The persistence layer preserves unknown fields. Do not add requirement records, context snapshot records, or migrations as part of the state-module extraction.

---

## 3. Subsystem Detailed Designs

### 1. Skills System
- **Modules**: `specharness/registry.py`, `specharness/installation.py`
- **Responsibilities**:
  - Lists 16 canonical skill names and verifies each `SKILL.md` entrypoint exists.
  - Safely copies skill folders to host directories (`.agents/skills/`, `.claude/skills/`, etc.) during installation.
  - Maintains checksum manifest in `.devflow/devflow-installations.json` to prevent overwriting modified files.

### 2. Context Engine
- **Modules**: `specharness/context_engine.py`, `specharness/session.py`
- **Responsibilities**:
  - Compiles registered sources into an assembled context payload for a specific task and skill.
  - Evaluates registered SHA-256 digests against disk files to detect stale sources.
  - Preserves required sources and ranks optional sources under the `budget_chars` argument. Current code measures encoded byte length; character-count behavior needs a separate compatibility decision.
  - Stores source fingerprints by session, task, and skill, then reports changed and removed sources. It does not store a full context snapshot.

### 3. Workflow and State Machine
- **Modules**: `specharness/workflow.py`, `specharness/governance.py`
- **Responsibilities**:
  - Enforces the 12-state task lifecycle:
    `SELECTED` → `SPECIFYING` → `SPEC_REVIEW` → `SPEC_APPROVED` → `DESIGNING` → `DESIGN_REVIEW` → `DESIGN_APPROVED` → `TEST_PLANNED` → `TASKS_READY` → `IMPLEMENTING` → `VERIFYING` → `ACCEPTED`.
  - Enforces that transitioning into `SPEC_APPROVED` and `DESIGN_APPROVED` requires recorded review records (`approve`).
  - Enforces that transitioning into `ACCEPTED` requires a passing verification gate (`gate`).
  - Supports `BLOCKED` branching from any active state.

### 4. Artifacts and Traceability
- **Modules**: `specharness/engine.py`, `specharness/artifacts.py`
- **Responsibilities**:
  - Registers work items (`feature`, `step`, `milestone`, `release`) with stable IDs and prerequisite lists.
  - Manages directed dependency edges: `depends_on`, `implements`, `verifies`, `derives_from`.
  - Rejects cyclic dependencies using cycle detection algorithms.
  - Executes transitive change invalidation (`invalidate`): propagates stale status to all dependent tasks when an upstream document changes.

### 5. Verification and Approvals
- **Modules**: `specharness/engine.py`, `specharness/assurance.py`
- **Responsibilities**:
  - `run_check`: Executes command argv locally with `shell=False`, capturing exit code, bounded stdout/stderr, runtime duration, and input source digests.
  - `gate`: Evaluates whether a task satisfies all conditions: prerequisite tasks accepted, declared checks verified passing, required reviews recorded, and zero stale/invalidated dependencies.
  - `approve`: Records source-scoped reviewer statements (stage, actor, role, rationale, source hash snapshot). Actor and role strings are not authenticated.
  - `audit`: Produces project-wide governance reports inspecting gate and review completeness.

### 6. Knowledge Engine
- **Modules**: `specharness/knowledge_engine.py`
- **Responsibilities**:
  - Records durable project findings, decisions, and domain lessons linked to specific source files.
  - Recalls one finding by exact key and reports whether its cited source digest is current.

### 7. Persistence and Locking
- **Modules**: `specharness/engine.py`, `specharness/workspace.py`
- **Responsibilities**:
  - Manages project metadata persistence in `.devflow/project.json` through `specharness/state.py`.
  - Serializes mutations via POSIX `fcntl.flock` advisory locking (`state.locked`).
  - Writes updates atomically via temporary file creation, `fsync`, and atomic `os.replace`.
  - Initializes standard scaffolding (`AGENTS.md`, `.devflow/`, `docs/`, `artifacts/`).

### 8. Host Integration
- **Modules**: `specharness/host.py`, `specharness/installation.py`
- **Responsibilities**:
  - Resolves configurable host root directories: default `.agents`, `.claude`, `.cursor`, `.gemini`.
  - Normalizes host paths and enforces safety checks (rejects `.devflow` collisions and directory traversal).
  - Generates deployment plans mapping skills and shared guidance to target directories.
  - Manages non-destructive uninstallation and backup archiving.

### 9. Tool Providers and MCP Registry
- **Modules**: `specharness/providers.py`
- **Responsibilities**:
  - Discovers tool providers from `.devflow/providers.json` or `shared/tool-providers-registry.json`.
  - Supports 4 tool categories: `review`, `code-intelligence`, `security-scan`, and `mcp`.
  - Standardizes integration for external CLI tools (`ocr`, `gitnexus`, `codebase-memory-mcp`, `ruff`).
  - Implements frontmatter tool requirement parsing for skills.

### 10. Diagnostics and Workspace Health
- **Modules**: `specharness/diagnostics.py`, `specharness/workspace.py`
- **Responsibilities**:
  - `doctor`: Scans target project health, verifies `.devflow/project.json` load integrity, audits registered artifact files, and checks expected skill presence.
  - `validate`: Audits workspace scaffold status against expected foundation documents (`docs/00-project/`).
