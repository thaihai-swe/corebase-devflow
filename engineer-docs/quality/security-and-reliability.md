> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Security Model and Reliability Architecture

This document defines the security boundaries, threat analysis, mitigations, storage reliability, and recovery procedures for CoreBase DevFlow.

---

## 1. Protected Assets

- **Target Repository Source Code**: Application code, tests, and configurations.
- **Project State & Evidence**: `.devflow/project.json`, task records, check logs, and digests.
- **Review Records**: Source-scoped reviewer assertions gating specification and design.
- **Host Process Credentials**: Environment variables, API keys, and shell execution tokens.

---

## 2. Threat Analysis and Safeguards

| Threat | Safeguard in Current Implementation | Residual Risk / Limitation |
|---|---|---|
| **Prompt Injection** in repo files | Explicit source registration and source-scoped context compilation | AI models may still follow malicious text in retrieved sources; host-level sandboxing required |
| **Forged Review Identity** | Review stage, actor, role, rationale, and source snapshot recorded | Actor strings are descriptive, not cryptographic; not certified for regulated sign-off |
| **False PASS Claims by AI** | External claims marked unverified; `gate()` requires locally executed check results | Unsandboxed commands could potentially manipulate local files if malicious |
| **Malicious Check Command** | `run_check` executes argv directly with `shell=False` | Runs with current user OS privileges; no container isolation in local CLI |
| **Path Traversal Escape** | `within()` resolves paths and rejects escaping target root | Race conditions or complex symlink setups require further OS-level hardening |
| **Stale Verification Snapshots** | SHA-256 digests of registered sources are verified during `gate()` | Modifying unregistered files does not invalidate gates |
| **External Tool & MCP Execution** | `providers.py` uses argument vectors without shell evaluation | External provider commands run with current user OS privileges |
| **Concurrent Writer Corruption** | POSIX advisory locking (`fcntl.flock`) and atomic file replacement (`os.replace`) | Hostile external processes can bypass advisory locks; Windows environments unverified |
| **Data Exfiltration** | Scoped context budgets and explicit source selection | No automated scanning for API secrets or sensitive keys in compiled context |

---

## 3. Storage Reliability and Atomic Writes

- **Atomic Replacement**: `state.save` writes JSON data to a unique temporary file, flushes file buffers, calls `os.fsync`, and replaces the target file atomically via `os.replace`. `engine.save` remains a compatibility export.
- **Directory Synchronization**: The parent directory is flushed with `fsync` on POSIX systems to ensure directory entry durability across power interruptions.
- **POSIX Advisory Locking**: State-mutating operations acquire an exclusive `fcntl.flock` lock (`.devflow/.write.lock`), preventing torn writes during concurrent invocations.

---

## 4. Recovery Guide

1. **Backup Verification**: Project backups and manifest copies are maintained under `.devflow/install-backups/`.
2. **Interrupted Runs**:
   - Inspect `.devflow/project.json` and run `specharness audit` to detect incomplete state transitions.
   - Re-execute registered checks.
3. **Corrupted State**:
   - Release any lingering lock file (`.devflow/.write.lock`) after ensuring writer processes have stopped.
   - Restore `.devflow/project.json` from git revision or local backup.
   - Re-run `gate()` and `audit()` to re-verify state before advancing tasks.
   - Never manually set `"accepted": true` in JSON to force gate bypass.
