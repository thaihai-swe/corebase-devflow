# Requirements Baseline

This baseline defines the intended DevFlow SDK. It separates implementation state from verification evidence. A source-code path is not proof that a requirement passed.

## 1. Functional requirements

| ID | User outcome and acceptance condition | Implementation | Verification |
|---|---|---|---|
| **PR-001** | An engineer can discover the supported skills and open each skill's instructions and supporting material. | Implemented: `skills/`, `specharness/registry.py` | Automated coverage: **NOT_RUN** |
| **PR-002** | An engineer can register work items and authoritative sources with stable IDs and content digests. | Implemented: `specharness/engine.py` | Automated coverage: **NOT_RUN** |
| **PR-003** | An agent can compile task context and receives an explicit incomplete result when required sources are missing, stale, or exceed the budget. | Partial: `specharness/engine.py`, `specharness/context_engine.py` | Automated coverage: **NOT_RUN**; budget unit is inconsistent with the `budget_chars` name |
| **PR-004** | An engineer can inspect changes to registered context between skill invocations. | Partial: `specharness/session.py` stores path-to-digest fingerprints by session, task, and skill | Automated coverage: **NOT_RUN**; full context snapshots are not stored |
| **PR-005** | A reviewer can record a review against a work item and detect when its reviewed sources change. | Partial: `specharness/workflow.py`, `specharness/assurance.py` | Automated coverage: **NOT_RUN**; actor and role are not authenticated |
| **PR-006** | An engineer can link project records with typed relationships and reject cycles. | Implemented: `specharness/engine.py` | Automated coverage: **NOT_RUN** |
| **PR-007** | An engineer can invalidate downstream work after an upstream change and see that prior acceptance no longer applies. | Implemented: `specharness/engine.py` | Automated coverage: **NOT_RUN** |
| **PR-008** | A reviewer can distinguish executed check evidence from external claims; acceptance requires current passing evidence for declared checks. | Implemented: `specharness/engine.py` | Automated coverage: **NOT_RUN** |
| **PR-009** | Project metadata survives interrupted writes and serializes concurrent POSIX writers. | Implemented: `specharness/state.py` | Automated coverage: **NOT_RUN** |
| **PR-010** | An engineer can record and recall a finding with its source and detect when that source changes. | Implemented: `specharness/knowledge_engine.py` | Automated coverage: **NOT_RUN** |
| **PR-011** | An adopter can install or remove kit-owned files without overwriting modified or project-owned files. | Partial: `install.sh`, `specharness/installation.py` | Automated coverage: **NOT_RUN**; real-host behavior is not demonstrated |
| **PR-012** | An adopter can discover and invoke skills in each host root that DevFlow claims to support. | Planned: `specharness/host.py`, `specharness/installation.py` | **NOT_RUN** in real hosts |
| **PR-013** | A team can use host-authenticated reviews and isolated checks when its governance requires them. | External: identity and execution isolation belong to the host or CI boundary | **NOT_RUN**; DevFlow makes no authentication or sandbox claim |
| **PR-014** | A team can complete and review repeatable delivery workflows in real projects. | Partial: local skills, CLI, and bookkeeping | End-to-end evidence: **NOT_RUN** |
| **PR-015** | An engineer can inspect registered external tool providers and run configured provider actions. | Partial: `specharness/providers.py`, `shared/tool-providers-registry.json` | Automated and provider integration coverage: **NOT_RUN** |
| **PR-016** | A project owner can identify the owner, status, source, review decision, and current version of a controlled engineering document. | Partial: project-owned documents and artifact metadata exist; lifecycle integration is incomplete | **NOT_RUN** |
| **PR-017** | A team can identify each requirement and acceptance criterion by stable ID and link them to design, tasks, tests, and evidence. | Planned: requirement-level registry and links are not implemented | **NOT_RUN** |
| **PR-018** | A reviewer can find uncovered requirements and see which downstream records need review after a change. | Partial: explicit graph invalidation exists; requirement coverage reporting is not implemented | **NOT_RUN** |
| **PR-019** | An engineer can resume an interrupted workflow and distinguish recorded work from work that still needs action. | Partial: invocation history and session fingerprints exist; workflow checkpoints are incomplete | **NOT_RUN** |
| **PR-020** | An adopter can preview, upgrade, roll back, and remove a supported DevFlow release while preserving project-owned data. | Partial: checksum-based managed-file installation exists | **NOT_RUN** across release and recovery scenarios |
| **PR-021** | An adopter can migrate a supported CoreBase SpecHarness project and inspect conflicts before applying changes. | Planned: current migration scan is inventory only | **NOT_RUN**; supported source versions and mappings are not established |

Implementation status describes code coverage. Verification status describes observed evidence. Change `NOT_RUN` only when the named check has run and its result is recorded.

## 2. Non-functional requirements

| ID | Quality requirement | Implementation | Verification |
|---|---|---|---|
| **NFR-01** | Mandatory context is never silently treated as complete when a required source is unavailable or omitted. | Partial: compiler returns incomplete status; budget accounting needs a consistent unit | **NOT_RUN** |
| **NFR-02** | State updates use atomic replacement and project-scoped POSIX locking. | Implemented: `specharness/state.py` | **NOT_RUN** |
| **NFR-03** | Decisions and evidence identify their target and the source snapshot they cover. | Partial: source digests are recorded; reviewer identity is descriptive | **NOT_RUN** |
| **NFR-04** | Check records distinguish pass, fail, not run, blocked, and deferred outcomes. | Implemented for local checks; external evidence cannot satisfy a gate by assertion | **NOT_RUN** |
| **NFR-05** | Project file access rejects paths outside the project root. | Implemented: `specharness/state.py:within` | **NOT_RUN** |
| **NFR-06** | The declared Python and operating-system support matches verified installation and runtime behavior. | Partial: Python 3.9+ is declared; locking is POSIX-only | **NOT_RUN** on the supported platform matrix |
| **NFR-07** | Session data can be inspected and recovered without being mistaken for authoritative project documents. | Partial: session fingerprints are stored in `.devflow/project.json` | **NOT_RUN** |
| **NFR-08** | Performance claims use measured workloads, declared inputs, and reproducible results. | Not measured; no numeric latency target is approved in this baseline | **NOT_RUN** |
| **NFR-09** | Trust labels and execution limits are visible; the kit does not claim secrets removal or sandboxing without evidence. | Partial: trust labels and unsandboxed execution are documented | **NOT_RUN** |
| **NFR-10** | CLI help, documentation, and installed commands describe the same supported interface. | Partial: CLI and documentation require reconciliation | **NOT_RUN** |
| **NFR-11** | Existing project files, JSON keys, IDs, and documented CLI behavior remain compatible across this architecture refactor. | Required for the shared-state extraction | Contract checks required before completion |

## 3. Release boundary

DevFlow is a repository-local SDK for documents, requirements, context engineering, and harness workflows. The coding host owns model invocation, user authorization, shell permissions, and any execution sandbox. DevFlow records local evidence and governance state; it does not certify correctness or authenticate a reviewer by itself.

General unattended production use remains **NO-GO** until host support, identity and execution boundaries, end-to-end delivery, upgrade recovery, and migration are verified. Supervised pilot use must disclose the limits above.
