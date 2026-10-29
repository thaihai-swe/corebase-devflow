> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Requirements Baseline

This baseline defines the intended DevFlow SDK. It separates implementation state from verification evidence. A source-code path is not proof that a requirement passed.
Local evidence is limited to the source-checkout suite. See [validation evidence](../release-operations/release-evidence.md). Installation, upgrades, and migration are excluded from this upgrade.

## 1. Functional requirements

| ID | User outcome and acceptance condition | Implementation | Verification |
|---|---|---|---|
| **PR-001** | An engineer can discover the supported skills and open each skill's instructions and supporting material. | Implemented: 16 skill packages and skill catalogue | Packaged-reference checks: PASS |
| **PR-002** | An engineer can register work items and authoritative sources with stable IDs and content digests. | Implemented: task/source registration with stable IDs and digests | Local task, source, and unknown-field contracts: PASS |
| **PR-003** | An agent can compile task context and receives an explicit incomplete result when required sources are missing, stale, or exceed the budget. | Implemented: one compiler, explicit budget units, and built-in skill prerequisites | See current context and workflow test results |
| **PR-004** | An engineer can inspect changes to registered context between skill invocations. | Implemented: acknowledged section manifests by conversation and work item | Local cross-skill reuse, removal, reset, and acknowledgment contracts: PASS; full document bodies are not stored |
| **PR-005** | A reviewer can record a review against a work item and detect when its reviewed sources change. | Implemented locally: source and artifact review snapshots | Local review freshness contracts: PASS; actor identity remains self-declared |
| **PR-006** | An engineer can link project records with typed relationships and reject cycles. | Implemented: typed dependency links and cycle rejection | Local cycle and coverage-link contracts: PASS |
| **PR-007** | An engineer can invalidate downstream work after an upstream change and see that prior acceptance no longer applies. | Implemented: explicit graph invalidation and stale-stage detection | Local invalidation and stale-stage contracts: PASS |
| **PR-008** | A reviewer can distinguish executed check evidence from external claims; acceptance requires current passing evidence for declared checks. | Implemented: declared-input local and provider execution records, history, and shared gates | Local evidence, input inventory, provider fixture, and acceptance contracts: PASS |
| **PR-009** | Project metadata survives interrupted writes and serializes concurrent POSIX writers. | Partial verification: atomic replacement and POSIX project locking | Local simulated replacement failure: PASS; power-loss and concurrent-process stress: NOT_RUN |
| **PR-010** | An engineer can record and recall a finding with its source and detect when that source changes. | Implemented: source-linked findings, exact recall, tags, and context selection | Local recall and stale-knowledge selection contracts: PASS |
| **PR-011** | An adopter can install or remove kit-owned files without overwriting modified or project-owned files. | Partial: `install.sh`, `specharness/installation.py` | Automated coverage: **NOT_RUN**; real-host behavior is not demonstrated |
| **PR-012** | An adopter can discover and invoke skills in each host root that DevFlow claims to support. | Planned: `specharness/host.py`, `specharness/installation.py` | **NOT_RUN** in real hosts |
| **PR-013** | A team can use host-authenticated reviews and isolated checks when its governance requires them. | External: identity and execution isolation belong to the host or CI boundary | **NOT_RUN**; DevFlow makes no authentication or sandbox claim |
| **PR-014** | A team can complete and review repeatable delivery workflows in real projects. | Implemented locally: strict six-stage contracts and legacy policy retention | Local delivery fixtures: PASS; real host and real project pilot: NOT_RUN |
| **PR-015** | An engineer can inspect registered external tool providers and run configured provider actions. | Partial: provider registry and declared task evidence | Local Python-provider execution fixture: PASS; external provider product integration: NOT_RUN |
| **PR-016** | A project owner can identify the owner, status, source, review decision, and current version of a controlled engineering document. | Implemented locally: artifact owner, work item, status, digest, and named review snapshots | Local ownership and review lifecycle contracts: PASS; authenticated approval: NOT_IMPLEMENTED |
| **PR-017** | A team can identify each requirement and acceptance criterion by stable ID and link them to design, tasks, tests, and evidence. | Implemented: explicit source-anchored trace records and typed links | Local requirement, criterion, task, test, and evidence-link fixtures: PASS; arbitrary document extraction is not provided |
| **PR-018** | A reviewer can find uncovered requirements and see which downstream records need review after a change. | Implemented locally: advisory coverage, stale definitions, and explicit invalidation | Local missing-link, stale-evidence, and invalidation contracts: PASS |
| **PR-019** | An engineer can resume an interrupted workflow and distinguish recorded work from work that still needs action. | Implemented locally: invocation records and conversation checkpoints | Local checkpoint and context-resumption contracts: PASS; live host recovery: NOT_RUN |
| **PR-020** | An adopter can preview, upgrade, roll back, and remove a supported DevFlow release while preserving project-owned data. | Partial: checksum-based managed-file installation exists | **NOT_RUN** across release and recovery scenarios |
| **PR-021** | An adopter can migrate a supported CoreBase SpecHarness project and inspect conflicts before applying changes. | Planned: current migration scan is inventory only | **NOT_RUN**; supported source versions and mappings are not established |

Implementation status describes code coverage. Verification status describes observed evidence. Change `NOT_RUN` only when the named check has run and its result is recorded.

## 2. Non-functional requirements

| ID | Quality requirement | Implementation | Verification |
|---|---|---|---|
| **NFR-01** | Mandatory context is never silently treated as complete when a required source is unavailable or omitted. | Implemented: missing mandatory content returns CONTEXT_INCOMPLETE | Local required-input and channel/total budget contracts: PASS |
| **NFR-02** | State updates use atomic replacement and project-scoped POSIX locking. | Implemented: `specharness/state.py` | **NOT_RUN** |
| **NFR-03** | Decisions and evidence identify their target and the source snapshot they cover. | Implemented locally: target, source, artifact, and execution input snapshots | Local freshness and stale-review contracts: PASS; identity remains descriptive |
| **NFR-04** | Check records distinguish pass, fail, not run, blocked, and deferred outcomes. | Implemented for local checks; provider outcomes remain explicit | Local passing, failing, timeout, blocked, and external-claim contracts: PASS; no assertion can manufacture verified evidence |
| **NFR-05** | Project file access rejects paths outside the project root. | Implemented: project-relative containment and pattern validation | Local path escape and outside-symlink checks; search paths are not configurable |
| **NFR-06** | The declared Python and operating-system support matches verified installation and runtime behavior. | Partial: Python 3.9+ and POSIX locking; CI matrix configured | Local macOS Python 3.9.6 suite: PASS; remote OS/version matrix: NOT_RUN |
| **NFR-07** | Session data can be inspected and recovered without being mistaken for authoritative project documents. | Implemented locally: operational conversation manifests and checkpoints | Local session and source-ownership contracts: PASS |
| **NFR-08** | Performance claims use measured workloads, declared inputs, and reproducible results. | Not measured; no numeric latency target is approved in this baseline | **NOT_RUN** |
| **NFR-09** | Trust labels and execution limits are visible; the kit does not claim secrets removal or sandboxing without evidence. | Implemented locally: preserved trust labels and explicit execution limits | Trust labels are preserved; no secrets-removal or sandbox claim |
| **NFR-10** | CLI help, documentation, and installed commands describe the same supported interface. | Partial: source CLI help, runtime documentation, and references reconciled | Local CLI and document-reference contracts: PASS; installed commands excluded from this upgrade |
| **NFR-11** | Existing project files, JSON keys, IDs, and documented CLI behavior remain compatible across this architecture refactor. | Implemented locally: additive schema-2 records and legacy task behavior | Local compatibility and unknown-field contracts: PASS; new strict task semantics are intentional |

## 3. Release boundary

DevFlow is a repository-local SDK for documents, requirements, context engineering, and harness workflows. The coding host owns model invocation, user authorization, shell permissions, and any execution sandbox. DevFlow records local evidence and governance state; it does not certify correctness or authenticate a reviewer by itself.

General unattended production use remains **NO-GO** until host support, identity and execution boundaries, end-to-end delivery, upgrade recovery, and migration are verified. Supervised pilot use must disclose the limits above.
