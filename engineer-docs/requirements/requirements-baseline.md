# Requirements Baseline

This document defines the functional (PR) and non-functional (NFR) requirements for the DevFlow engineering harness, distinguishing implemented features from current release blockers.

## 1. Functional Requirements (PR)

| ID | Requirement | Implementation / Current Evidence |
|---|---|---|
| **PR-001** | Discover 16 named engineering skills with skill instructions and supporting materials | `skills/` and `specharness/registry.py`; unit tests |
| **PR-002** | Register tasks and authoritative sources with stable IDs and digests | `specharness/engine.py:add_task/add_source` |
| **PR-003** | Assemble context without silently truncating mandatory registered sources | `specharness/context_engine.py:assemble`; character budget |
| **PR-004** | Identify changed required sources and session context deltas | `specharness/context_engine.py`, `specharness/session.py` |
| **PR-005** | Reject illegal local state transitions and require source-scoped review records | `specharness/workflow.py:transition` |
| **PR-006** | Record typed artifact links and reject dependency cycles | `specharness/engine.py:link` |
| **PR-007** | Propagate explicit change invalidation to dependent work items | `specharness/engine.py:invalidate` |
| **PR-008** | Require locally verified check evidence for `gate()` to pass | `specharness/engine.py:run_check/gate` |
| **PR-009** | Persist local project state and handle concurrent POSIX writers safely | `specharness/engine.py:locked/save` with POSIX `flock` |
| **PR-010** | Govern sourced knowledge entries | `specharness/knowledge_engine.py` |
| **PR-011** | Safely install owned skill files without overwriting adopter edits | `install.sh`, `specharness/installation.py`; tests |
| **PR-012** | Support verified real-host installation and invocation | **Not demonstrated** (Release blocker) |
| **PR-013** | Authenticate approvals and isolate untrusted check execution | **Not implemented** (Release blocker) |
| **PR-014** | Prove repeatable end-to-end delivery across real projects | **Local smoke only** (Release blocker) |

> [!NOTE]
> PR-001 through PR-011 are verified in the local test suite. PR-012 through PR-014 represent blockers for unattended production certification.

---

## 2. Non-Functional Requirements (NFR)

| ID | Quality Expectation | Implementation Status / Evidence |
|---|---|---|
| **NFR-01** | No silent loss of mandatory context | Covered by context engine tests; deterministic char-budget semantics |
| **NFR-02** | File-backed write integrity | Atomic replace (`os.replace`), `fsync`, directory sync, POSIX advisory lock |
| **NFR-03** | Traceable decisions | Source-scoped review records (actor, role, rationale, source snapshot); non-authenticated |
| **NFR-04** | Repeatable local checks | Executed commands capture exit code, stdout/stderr, and runtime duration; unsandboxed |
| **NFR-05** | Safe relative path access | `within()` resolves and rejects paths outside project root |
| **NFR-06** | Host portability | Python 3.9+ syntax compatibility; POSIX advisory lock requires POSIX environment |
| **NFR-07** | Recoverable sessions | Session context snapshots and delta tracking implemented |
| **NFR-08** | Performance | Deterministic CLI sub-second latency; large repo benchmarks pending |
| **NFR-09** | Confidentiality | Source trust labels; no automated secrets scrubbing |
| **NFR-10** | Usability | Standard CLI interface with 24 actions; 16 structured skill packages |
