# CoreBase SpecHarness — architecture and responsibilities

## Purpose
Repository-native software engineering harness. It structures work for external AI coding hosts; it does **not** implement a new model loop, tools sandbox, or privileged command authorization service.

## Components
1. **Skills:** 16 staged engineering procedures. Source of process guidance and artifact templates, not enforcement authority.
2. **Context:** `specharness/context_engine.py` assembles task-scoped declared sources, checks required source fingerprints, and refuses silent required-context truncation. Heuristic optional ranking is not semantic retrieval.
3. **Workflow:** `specharness/workflow.py` enforces selected sequential work-item transitions. Actor strings are audit labels, not identity verification.
4. **Knowledge:** `specharness/knowledge_engine.py` stores sourced findings with source SHA-256 and returns STALE on drift.
5. **Traceability:** `engine.py` stores typed dependency links, checks cycles and invalidates downstream tasks. Not yet a full general graph database.
6. **Evidence:** `run_check` executes developer-chosen subprocess commands with no shell, caps duration/output, binds declared source snapshots before/after. It is NOT sandboxed. Only trusted developers may choose commands.
7. **Persistence:** project-local JSON, atomic replace, POSIX advisory writer locking. Not a multi-host/distributed transaction mechanism.
8. **Host adapters:** `registry.py` detects and installs the 16 skill directories, without claiming universal host compatibility.

## Trust boundaries
- Project source text and model-generated content can include hostile instructions. The host must isolate tool permissions.
- CLI actor metadata is not authenticated approval. Human governance remains external.
- The checked file snapshot includes declared requirement sources, **not** the entire repository or Git revision.
- A passing local command confirms only its observed exit code, not correctness of software semantics.

## Canonical workflow
Product → Architecture → Roadmap → Milestone → Feature Spec → Design → Test Plan → Tasks → Implement → Verify → Release.

## Deliberately deferred
Git/CI attestation, sandboxed test runner, Windows locking, strong authentication, host-by-host conformance, semantic retrieval, codebase-wide fingerprints, full upstream migration, and production security review.
