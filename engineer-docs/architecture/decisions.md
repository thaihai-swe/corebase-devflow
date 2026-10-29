> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Architecture Decision Records (ADRs)

This document consolidates key architectural decisions made for CoreBase DevFlow.

---

## ADR-001: Repository-Native Harness (No Replacement Agent Loop)

- **Status**: Adopted
- **Context**: AI coding hosts (Codex, Claude Code, Cursor) already manage LLM API interaction, user prompts, shell permissions, and tool orchestration. A secondary agent loop would duplicate orchestration, add latency, and expand attack surfaces.
- **Decision**: DevFlow operates strictly as a repository-local engineering support harness. It provides structured skill packages, context compilation, project state, and quality gates. Model execution and shell permissions remain the host's responsibility.
- **Consequences**: Lower operational complexity and no requirement for external orchestration servers. Real host integration relies on host skill discovery mechanisms.

---

## ADR-002: File-Backed State and Evidence Storage

- **Status**: Adopted for local baseline
- **Context**: Engineering harnesses need durable state across coding sessions without requiring external databases or server processes.
- **Decision**: Store harness metadata in `.devflow/project.json` using atomic file replacement (`os.replace`) and POSIX advisory locking (`fcntl.flock`). Use SHA-256 digests to bind evidence and approvals to specific source revisions.
- **Consequences**: High inspectability, zero database overhead, and clean Git repository compatibility. POSIX locking limits cross-platform concurrency on non-POSIX systems; multi-tenant access requires external container isolation.

---

## ADR-003: Structured Skill Packages with Progressive Disclosure

- **Status**: Adopted
- **Context**: Monolithic system prompts overwhelm context windows and blur accountability across engineering phases.
- **Decision**: Package 16 distinct engineering skills (`skills/devflow-*`). Each skill owns exactly one phase or capability, defines a concise `SKILL.md` entry point, and progressively discloses detailed `references/`, `templates/`, and `examples/` on demand.
- **Consequences**: Deterministic context consumption and clear artifact ownership. Skills provide procedural instructions; executable enforcement remains in the Python harness and user CI.

---

## ADR-004: Shared State Primitives and Record Ownership

- **Status**: Adopted
- **Context**: Several modules import persistence helpers from the task engine. This makes the task engine both a domain module and a persistence module. Project records also need clear owners so document text is not copied into harness state.
- **Decision**: Put path validation, digest, JSON load/save, file locking, atomic replacement, and mutation locking in `specharness/state.py`. Put skill identifiers in `specharness/registry.py`. Keep domain records in their current JSON sections and keep project document bodies in project files. Preserve the schema and re-export existing state helpers from `specharness/engine.py`.
- **Consequences**: Internal modules depend on state primitives rather than the task engine. Existing callers and project files keep their current interface. Requirement-level records and full context snapshots need separate compatibility decisions before implementation.

The skill identifier allowlist decision in ADR-004 was superseded: custom non-blank skill IDs are accepted and receive generic contracts. Built-in skill contracts remain in `specharness/routes.py`. The state ownership decision remains in effect.
