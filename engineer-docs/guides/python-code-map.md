# Python Code Map and Inventory

This document maps all Python source files in the repository to their system responsibilities and integration roles.

---

## 1. Core Harness Modules (`specharness/`)

| File | Subsystem | Responsibility |
|---|---|---|
| [`__init__.py`](../../specharness/__init__.py) | Package Root | Exposes public package exports and versions. |
| [`__main__.py`](../../specharness/__main__.py) | CLI Entry Point | Dispatches subcommands (`init`, `task`, `source`, `compile`, `transition`, `gate`, `bench`, etc.). |
| [`engine.py`](../../specharness/engine.py) | Engine Core | Task registration, source management, evidence ledger, DAG links, and invalidation traversal. |
| [`context_engine.py`](../../specharness/context_engine.py) | Context Pipeline | 5-stage context assembly: source ranking, section extraction, and byte budget enforcement. |
| [`session.py`](../../specharness/session.py) | Session Manager | Multi-turn delta context compilation, acknowledgment caching, and resumption checkpoints. |
| [`workflow.py`](../../specharness/workflow.py) | State Machine | 12-state FSM transitions, valid edge guards, and approval requirements. |
| [`policy.py`](../../specharness/policy.py) | Acceptance Policy | Strict acceptance checks, prerequisite stage validation, and evidence snapshot rules. |
| [`routes.py`](../../specharness/routes.py) | Skill Contracts | Delivery stage entry/exit states, required artifacts, and skill contracts. |
| [`registry.py`](../../specharness/registry.py) | Skill Registry | The 16 canonical DevFlow SDLC skills catalogue. |
| [`assurance.py`](../../specharness/assurance.py) | Governance | Review tracking, stage approvals, audit reports, and migration scan. |
| [`governance.py`](../../specharness/governance.py) | Governance Rules | Mandatory review requirements by task scope and stage. |
| [`knowledge_engine.py`](../../specharness/knowledge_engine.py) | Memory | Grounded project memory persistence (`remember` and `recall`). |
| [`check_inputs.py`](../../specharness/check_inputs.py) | Evidence Integrity | Check input declarations and cryptographic content fingerprinting. |
| [`verification_config.py`](../../specharness/verification_config.py) | Verification Rules | Configures verification checks and timeouts. |
| [`providers.py`](../../specharness/providers.py) | Provider Runtime | External tool provider adapters and subprocess runners. |
| [`workspace.py`](../../specharness/workspace.py) | Workspace Isolation | Workspace directory layout and file sandboxing. |
| [`installation.py`](../../specharness/installation.py) | Host Installer | Target repository installation planner and apply logic. |
| [`host.py`](../../specharness/host.py) | Host Environment | AI host integration (Claude Code, Cursor, Codex, OpenCode). |
| [`diagnostics.py`](../../specharness/diagnostics.py) | Diagnostics | System health and environment checks. |
| [`visualizer.py`](../../specharness/visualizer.py) | Web Visualizer | Local HTTP server serving product page and documentation. |
| [`coverage.py`](../../specharness/coverage.py) | Coverage Advisory | PRD requirement to test case trace coverage reporter. |
| [`text_sections.py`](../../specharness/text_sections.py) | Markdown Parser | Heading-based Markdown section extraction. |
| [`state.py`](../../specharness/state.py) | State Persistence | Atomic JSON writes with POSIX file locking. |
| [`artifacts.py`](../../specharness/artifacts.py) | Artifact Ledger | Deliverable registration and SHA-256 fingerprint tracking. |
| [`workflow_profiles.py`](../../specharness/workflow_profiles.py) | Workflow Profiles | Lifecycle profiles (strict, standard, fast). |

---

## 2. Empirical Benchmark Suite (`specharness/benchmarks/`)

| File | Role | Responsibility |
|---|---|---|
| [`__init__.py`](../../specharness/benchmarks/__init__.py) | Package Root | Exposes lazy-loaded `run_benchmark` function. |
| [`runner.py`](../../specharness/benchmarks/runner.py) | CLI Runner | Runs 20 scenarios, captures Git SHA and runtime, writes `results.json`. |
| [`dataset.py`](../../specharness/benchmarks/dataset.py) | Test Dataset | 20 deterministic scenarios (Gate Pass, AST Symbol, DAG Invalidation, Token Budget). |
| [`evaluators.py`](../../specharness/benchmarks/evaluators.py) | Evaluator Engines | Unit test execution, `ast.parse` symbol resolution, DAG reachability, and token estimation. |
| [`baselines.py`](../../specharness/benchmarks/baselines.py) | Paradigm Runners | Evaluates `raw_llm`, `ide_copilot`, `autonomous_agent`, and `devflow_harness`. |
| [`results.json`](../../specharness/benchmarks/results.json) | Run Evidence | Immutable empirical results ledger. |

---

## 3. Tool Scripts (`tools/`)

| File | Responsibility |
|---|---|
| [`check_contracts.py`](../../tools/check_contracts.py) | Validates local documentation links and packaged skill file references. |
| [`context_cost_report.py`](../../tools/context_cost_report.py) | Measures skill token delivery and delta context costs across sample fixtures. |

---

## 4. Test Suite (`tests/`)

| File | Scope |
|---|---|
| [`test_benchmarks.py`](../../tests/test_benchmarks.py) | Validates dataset integrity, AST evaluators, DAG reachability, and full benchmark runner. |
| [`test_harness.py`](../../tests/test_harness.py) | Core engine, source registration, task lifecycle, and gating. |
| [`test_workflow.py`](../../tests/test_workflow.py) | FSM transitions, state validations, and approval rules. |
| [`test_context.py`](../../tests/test_context.py) | Context assembly, ranking, and section extraction. |
| [`test_state.py`](../../tests/test_state.py) | Atomic persistence, locking, and JSON state loading. |
| [`test_cli.py`](../../tests/test_cli.py) | CLI argument parsing and subcommand execution. |
| [`test_evidence.py`](../../tests/test_evidence.py) | Check input declarations and cryptographic fingerprinting. |
| [`test_coverage.py`](../../tests/test_coverage.py) | Requirement-to-check coverage matrix reporter. |
