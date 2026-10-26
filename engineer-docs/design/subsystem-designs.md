# Subsystem Technical Designs

This document defines the technical design, responsibilities, data structures, and contracts for each subsystem in the `specharness` Python package.

---

## 1. Subsystem Index

| Subsystem | Core Python Modules | Primary Interface |
|---|---|---|
| [Skills System](#1-skills-system) | `specharness/registry.py`, `installation.py` | `discover_skills()`, `install()` |
| [Context Engine](#2-context-engine) | `specharness/context_engine.py`, `session.py` | `assemble()`, `diff_session()` |
| [Workflow & State Machine](#3-workflow-and-state-machine) | `specharness/workflow.py`, `governance.py` | `transition()`, `validate_transition()` |
| [Artifacts & Traceability](#4-artifacts-and-traceability) | `specharness/engine.py`, `artifacts.py` | `add_task()`, `link()`, `invalidate()` |
| [Verification & Approvals](#5-verification-and-approvals) | `specharness/engine.py`, `assurance.py` | `run_check()`, `gate()`, `approve()`, `audit()` |
| [Knowledge Engine](#6-knowledge-engine) | `specharness/knowledge_engine.py` | `remember()`, `recall()` |
| [Persistence & Locking](#7-persistence-and-locking) | `specharness/engine.py`, `workspace.py` | `load()`, `save()`, `locked()` |
| [Host Integration](#8-host-integration) | `specharness/host.py`, `installation.py` | `plan_host()`, `install_for_host()` |

---

## 2. Common Architectural Contracts

All subsystems adhere to these core invariants:
- **Direct Python Invocation**: CLI commands dispatch directly to library functions without network or IPC overhead.
- **Project JSON Authority**: Durable state lives in `.devflow/project.json` in the target repository root.
- **Fail-Loud Validation**: Public APIs raise `ContractError` on illegal states, schema mismatches, cyclic dependencies, or path escapes.
- **Unsandboxed Local Execution**: Check commands run with caller privileges; untrusted inputs must be reviewed before execution.
- **Descriptive Identity**: Approval records store actor and role as strings; authentication remains external.

---

## 3. Subsystem Detailed Designs

### 1. Skills System
- **Modules**: `specharness/registry.py`, `specharness/installation.py`
- **Responsibilities**:
  - Discovers 16 local skills by inspecting `skills/devflow-*/SKILL.md`.
  - Parses YAML frontmatter (`name`, `description`).
  - Safely copies skill folders to host directories (`.agents/skills/`, `.claude/skills/`, etc.) during installation.
  - Maintains checksum manifest in `.devflow/devflow-installations.json` to prevent overwriting modified files.

### 2. Context Engine
- **Modules**: `specharness/context_engine.py`, `specharness/session.py`
- **Responsibilities**:
  - Compiles registered sources into an assembled context payload for a specific task and skill.
  - Evaluates registered SHA-256 digests against disk files to detect stale sources.
  - Prioritizes mandatory sources; ranks optional sources and truncates cleanly if total character count exceeds the declared budget (`--budget-chars`, default 20,000).
  - Records session context snapshots and computes source deltas (`added`, `removed`, `modified`).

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
  - `approve`: Records source-scoped reviewer statements (stage, actor, role, rationale, source hash snapshot).
  - `audit`: Produces project-wide governance reports inspecting gate and review completeness.

### 6. Knowledge Engine
- **Modules**: `specharness/knowledge_engine.py`
- **Responsibilities**:
  - Records durable project findings, decisions, and domain lessons linked to specific source files.
  - Provides scoped recall queries to retrieve findings by tag or source path without polluting LLM context windows.

### 7. Persistence and Locking
- **Modules**: `specharness/engine.py`, `specharness/workspace.py`
- **Responsibilities**:
  - Manages project metadata persistence in `.devflow/project.json`.
  - Serializes mutations via POSIX `fcntl.flock` advisory locking (`engine.locked`).
  - Writes updates atomically via temporary file creation, `fsync`, and atomic `os.replace`.
  - Initializes standard scaffolding (`AGENTS.md`, `.devflow/`, `docs/`, `artifacts/`).

### 8. Host Integration
- **Modules**: `specharness/host.py`, `specharness/installation.py`
- **Responsibilities**:
  - Resolves supported host root conventions: Codex (`.agents`), Claude Code (`.claude`), Cursor (`.cursor`).
  - Generates deployment plans mapping skills and shared guidance to target directories.
  - Manages non-destructive uninstallation and backup archiving.
