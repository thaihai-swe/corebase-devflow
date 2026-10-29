> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Subsystem Technical Designs

This document defines the technical design, responsibilities, data structures, and contracts for each subsystem in the `specharness` Python package.

---

## 1. Subsystem Index

| Subsystem | Core Python Modules | Primary Interface |
|---|---|---|
| [Skills System](#1-skills-system) | `specharness/routes.py`, `installation.py` | `contract()`, `installation.plan()` |
| [Context Engine](#2-context-engine) | `specharness/context_engine.py`, `session.py` | `assemble()`, `compile_delta()` |
| [Workflow & State Machine](#3-workflow-and-state-machine) | `specharness/workflow.py`, `governance.py` | `transition()`, `require_reviews()` |
| [Artifacts & Traceability](#4-artifacts-and-traceability) | `specharness/engine.py`, `artifacts.py` | `add_task()`, `register()`, `link()`, `invalidate()` |
| [Verification & Approvals](#5-verification-and-approvals) | `specharness/engine.py`, `assurance.py` | `run_check()`, `gate()`, `approve()`, `audit()` |
| [Knowledge Engine](#6-knowledge-engine) | `specharness/knowledge_engine.py` | `remember()`, `recall()` |
| [Persistence & Locking](#7-persistence-and-locking) | `specharness/state.py`, `workspace.py` | `load()`, `save()`, `locked()` |
| [Host Integration](#8-host-integration) | `specharness/host.py`, `installation.py` | `host.plan()`, `installation.plan()` |
| [Tool Providers & MCP](#9-tool-providers-and-mcp-registry) | `specharness/providers.py` | `load_registry()`, `execute_action()` |
| [Workspace Health](#10-workspace-health) | `specharness/workspace.py` | `validate()` |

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
| Requirement | `traces` references canonical source headings | Product or engineering owner | Explicit requirement, criterion, implementation-task, and test-case IDs; advisory coverage |
| Source | `sources[path]` | Project owner registers the source | Trust label, digest, and required work-item IDs |
| Work item | `tasks[id]` | Engineering workflow | Scope, state, prerequisites, checks, approvals, and acceptance flag |
| Relationship | `links[]` | Work-item or artifact operation | `parent`, `child`, and `kind`; invalidation follows explicit graph traversal |
| Context | Transient compiler result; conversation manifests in project state | Context compiler | Explicit conversation and work-item key; section fingerprints and acknowledgment; no full document-body snapshot |
| Evidence | `evidence[target][check]` | Local runner or declared external evidence | Status, command, run ID, diagnostic revision, source snapshot, and declared input inventory |
| Review decision | `approvals[target][stage]` | Named reviewer (self-declared) | Rationale and source snapshot; not identity-authenticated |
| Invocation | `skill_invocations[]` | Host skill procedure and local CLI | Started and terminal status, input snapshots, output checks, and permitted handoffs |
| Knowledge | `knowledge[key]` | Named contributor | Finding, source path, source digest, and freshness status |

Schema version 2 remains unchanged. The runtime adds strict task metadata, review artifact snapshots, execution history, conversation manifests, and explicit trace records. The persistence layer preserves unknown fields. Installation and migration behavior is outside this upgrade.

---

## 3. Subsystem Detailed Designs

### 1. Skills System
- **Modules**: `specharness/routes.py`, `specharness/installation.py`
- **Responsibilities**:
  - Applies built-in contracts to known skills and generic contracts to custom skill IDs. Diagnostics checks discovered skill package entrypoints.
  - Safely copies skill folders to host directories (`.agents/skills/`, `.claude/skills/`, etc.) during installation.
  - Maintains checksum manifest in `.devflow/devflow-installations.json` to prevent overwriting modified files.

### 2. Context Engine
- **Modules**: `specharness/context_engine.py`, `specharness/session.py`
- **Responsibilities**:
  - Compiles registered sources into an assembled context payload for a specific task and skill.
  - Evaluates registered SHA-256 digests against disk files to detect stale sources.
  - Uses one compiler for all context commands. Preserves required sections and ranks optional sources under explicit byte or character limits.
  - Uses fixed compiler defaults. Register required sources and read other files through host tools; project selection overrides are not supported.
  - Stores acknowledged section fingerprints by conversation and work item. Reports changes and removals. Requires a full baseline after context reset.
  - Selects current applicable project knowledge. Reports stale findings instead of injecting them.

### 3. Workflow and State Machine
- **Modules**: `specharness/workflow.py`, `specharness/governance.py`
- **Responsibilities**:
  - Enforces the 12-state task lifecycle:
    `SELECTED` → `SPECIFYING` → `SPEC_REVIEW` → `SPEC_APPROVED` → `DESIGNING` → `DESIGN_REVIEW` → `DESIGN_APPROVED` → `TEST_PLANNED` → `TASKS_READY` → `IMPLEMENTING` → `VERIFYING` → `ACCEPTED`.
  - Enforces that transitioning into `SPEC_APPROVED` and `DESIGN_APPROVED` requires recorded review records (`approve`).
  - Enforces that transitioning into `ACCEPTED` requires a passing verification gate (`gate`).
  - Supports `BLOCKED` branching from any active state.
  - Applies strict_v1 to new tasks. Legacy records keep their policy. Skill exit records completed stages and their input/output snapshots. Both acceptance commands share the evaluator.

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
  - `run_check`: Executes argv locally with `shell=False`. Captures the result, a truncated output record, duration, declared input inventory, and required-source digests. Subprocess capture itself is not a streaming memory limit.
  - `gate`: Evaluates prerequisites, current declared evidence, review snapshots, invalidation, and strict stage completion. Structured reasons explain blocked conditions. Coverage findings are advisory.
  - `approve`: Records reviewer statements with source and named-artifact snapshots. Updates reviewed artifact status in the same write. Actor and role are not authenticated.
  - `audit`: Produces project-wide governance reports inspecting gate and review completeness.

### 6. Knowledge Engine
- **Modules**: `specharness/knowledge_engine.py`
- **Responsibilities**:
  - Records durable project findings, decisions, and domain lessons linked to specific source files.
  - Recalls one finding by exact key and reports source freshness. Optional tags and work-item IDs support current finding selection during compilation.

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

### 10. Workspace Health
- **Module**: `specharness/workspace.py`
- **Responsibilities**:
  - `validate`: Audits workspace scaffold status against expected foundation documents (`docs/00-project/`).

### Runtime contracts and advisory coverage

- `routes.py` defines built-in skill contracts. The six delivery skills have stage prerequisites and required output headings. Other non-blank skill IDs receive generic contracts.
- `skill_lifecycle.py` checks entry inputs, exit outputs, ownership, and handoffs. Failed operations do not advance state. These checks establish structure, not engineering quality.
- `check_inputs.py` shares declared-input capture and freshness rules across local checks, provider checks, gates, and coverage.
- `coverage.py` registers explicit source-linked trace definitions and reports missing links or evidence. Reports do not change acceptance.

See the [runtime workflow](../guides/runtime-workflow.md) for public commands and configuration.
