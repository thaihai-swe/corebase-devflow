# Engineering contract and failure semantics

## Authority and boundaries

The shared Context Engineer is a capability within the explicitly selected skill, not a new actor or autonomous service. Read-only context planning, scoped symbol fallback, freshness checks and dual-axis evidence validation are optional deterministic helpers in `tools/`. The contract and project repository remain authoritative; selected context and receipts are derived observations.
The project repository owns requirements, code, verification and approvals. DevFlow owns skill instructions and installer-managed files identified by SHA-256. Host permission controls inference, context-window allocation and tool execution; a skills package cannot assert that permissions were granted. Each manually invoked `SKILL.md` follows its `references/contract.json`, and cross-skill context and provenance rules are defined in `shared/`. Project standards and domain indexes point to canonical rules by scope and bounded context; examples and knowledge notes never become instruction authority. The project retains canonical requirements, decisions, tests and knowledge; optional Python checkers only inspect declared structure. Instruction trust and engineering-source authority are distinct (see [context design](../design/context-knowledge-design.md)).

## Configuration precedence
Explicit install flags take precedence over documented defaults. Named host aliases are normalized to a dedicated project-relative host directory. Existing adopter documents are preserved, never overwritten by scaffolding. There is no independent kit configuration registry.

## Artifact semantics
A document may be NOT_STARTED, DRAFT, IN_REVIEW, ACCEPTED, BLOCKED, STALE, or SUPERSEDED; ACCEPTED denotes accepted documentation, not release authorization. Execution evidence must separately contain exact command, exit code, timestamp, environment, revision, and reference to immutable or retained output. Stale evidence must be marked STALE, never automatically refreshed.

## Handoff contract
A handoff states source revision and working-tree status, work ID, upstream artifact paths, consumed AC/TEST/TASK identifiers, completed and pending tasks, one next bounded action, produced artifacts, blockers, verification status, and next stage. Missing fields are reported, not guessed. A `suggested_next_manual_skill` is a suggestion only; the user explicitly invokes each subsequent skill. If preconditions fail, write an explicit blocker report without fabricating implementation evidence.

## Failure and recovery
Installer preflight identifies unowned paths, modified ownership entries, unsafe symlinks and manifests. Writes use atomic replacement; errors attempt compensating rollback. A system crash or power interruption cannot be claimed transactional: inspect managed-file hashes and rerun validate before further actions. Never automatically delete an unowned artifact. An interrupted engineering stage resumes from repository revision and artifact provenance, not assistant conversation memory.

## Design tradeoffs
No daemon, task scheduler or central orchestration store is provided. This reduces portability cost, but skill compliance depends on host behavior and independent project checks. Optional structural validators cannot certify semantic correctness or human approval.
