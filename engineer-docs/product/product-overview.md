> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Product Overview

**CoreBase DevFlow** is a repository-native, Python-based engineering support harness for AI coding assistants and human developers. It combines sixteen structured engineering skills, project-local records, selected context, workflow controls, source-based traceability, quality evidence and sourced knowledge.

## Problem Statement

Generative assistants can produce plans and code while overlooking approved requirements, changes, relevant design constraints or whether tests actually ran. DevFlow supplies repeatable procedures and locally checkable prerequisites. It **does not** guarantee software correctness or replace code review, CI, secure execution or host permission enforcement.

## Audience and Deployment Model

- Engineers using an AI coding host to work on new or existing repositories.
- Tech leads reviewing feature, development-step and milestone completeness.
- Maintainers extending skills, contracts and adapters.

The distribution is a local Python package and Markdown skill repository. It requires no hosted server, model-provider API, database server or vector index. The AI host reads skill instructions and performs code changes separately.

## Main Capabilities

- **Skills**: 16 structured skills (`skills/devflow-*/SKILL.md`) providing step-by-step procedures, templates, and quality checklists.
- **Context Engine**: Compiles required context sources with explicit byte or character budgets and acknowledged conversation deltas (`specharness/context_engine.py`, `specharness/session.py`).
- **Task & Evidence Engine**: Tracks tasks, checks, and locally executed evidence (`specharness/engine.py`).
- **Workflow State Machine**: Enforces stage transitions and review gates (`specharness/workflow.py`).
- **Traceability**: Manages directed dependencies and invalidation propagation (`specharness/engine.py`).
- **Assurance**: Captures review statements and audits verification gates (`specharness/assurance.py`).
- **Knowledge Engine**: Manages durable, source-linked project memory (`specharness/knowledge_engine.py`).

## Scope and Boundaries

### Included Functionality
- 16 skill packages with local references, handoff rules, and artifact templates.
- Task and source registration, context readiness calculation, and session context deltas.
- Strict six-stage delivery for new tasks, current artifact reviews, and shared acceptance rules. Legacy tasks keep their policy.
- Graph links, cycle rejection, and transitive invalidation.
- Local check execution with captured exit codes, outputs, and source digest comparisons.
- Source-scoped reviewer records and audit reporting.
- Persistent source-linked findings with tags, work-item applicability, and current context selection.
- Explicit requirement and test trace records with advisory coverage reports.
- Resumable session checkpoints and checked skill handoffs.
- Conservative manifest-driven skill file installation.

### Not Included as Production Functionality
- Model execution loop, universal sandbox, authentication, or authenticated reviewer identity.
- Verified Claude/Codex/Cursor live host adapters or remote CI attestations.
- Full repository revision attestation or cross-platform concurrency beyond POSIX advisory locks.
- Automatic full-lifecycle synthesis from raw PRDs.

### Ownership Boundaries
The **host** controls model invocation, shell permissions, and developer authorization. The **project repository** owns code and authoritative engineering documentation. The **harness** owns local task/context/evidence bookkeeping only within its declared execution boundary. Skills provide instructions, not executable security policies.

## Use Cases

- **UC-01 New Project (Greenfield)**: Developer defines product goals with `devflow-product-define`, establishes architecture, creates roadmap and milestones, then delivers features through specify → design → tests → tasks → implement → verify.
- **UC-02 Existing Project Change (Brownfield)**: Developer runs discovery on existing code and tests, registers authoritative sources, compiles context, and delivers changes with regression verification.
- **UC-03 Milestone Delivery (e.g. M04-S01)**: Project with accepted prior milestones registers milestone requirements, compiles scoped context, and delivers individual steps through the 6-skill engineering loop.
- **UC-04 Change Invalidation**: Upstream source or requirement changes trigger explicit invalidation, propagating stale status across downstream work items and requiring re-review.
- **UC-05 Release Review**: Collects scope-specific acceptance results, test logs, and security checks to produce an objective release readiness decision.

## Vision and Product Principles

### Vision
Make the route from a software requirement to verified implementation legible, reproducible, and auditable when AI assists engineering work.

### Product Principles
1. **Requirements first:** behavior and acceptance criteria precede implementation claims.
2. **One authoritative source:** source files and approval records are referenced, not duplicated.
3. **Context with provenance:** every input is identified, classified, and checked for staleness.
4. **Deterministic gates:** a successful-looking model response is not executable test evidence.
5. **Human review:** architecture choices and approvals retain accountable reviewers.
6. **Repository native:** file-backed operation; no external cloud control plane required.
7. **Honest limits:** expose missing inputs, incomplete tests, unsupported hosts, and blocked gates.
