# Software requirements / behavioral contracts

## SR-001 Work item creation

`add_task(root,id,scope,prerequisites,checks)` accepts `feature`, `step`, `milestone`, `release`; rejects duplicate/malformed IDs. Required acceptance checks should be declared before implementation.

## SR-002 Context compilation

`assemble(root,task,skill,budget_chars)` returns `READY` or `CONTEXT_INCOMPLETE`, selected sources, missing/stale mandatory sources and omitted optional paths. Budget is currently a **character count**, not a tokenizer-specific token measure.

## SR-003 Lifecycle

`transition()` validates allowed `NEXT` edges. `SPEC_APPROVED` and `DESIGN_APPROVED` require recorded reviews; transition into `ACCEPTED` checks the evidence gate.

## SR-004 Evidence

`run_check()` executes an argument vector with `shell=False`, captures bounded output, elapsed time and source snapshot, and blocks when required sources change. The command remains privileged as the local caller; it is not sandboxed.

## SR-005 Traceability

`link(parent,child,kind)` permits `depends_on`, `implements`, `verifies`, `derives_from` and rejects cycles. `invalidate(source)` traverses known dependencies. No semantic inference of undocumented links is guaranteed.

## SR-006 Review

`approve()` records an actor, role, rationale and source snapshot. Caller-provided identity is descriptive, **not authenticated**.

## SR-007 Installation

`skill_installer.install()` protects modified/unowned target files and records a manifest. Host activation and reliable upgrade rollback still need real-environment validation.
